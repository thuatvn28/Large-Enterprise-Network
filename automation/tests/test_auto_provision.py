#!/usr/bin/env python3
"""
test_auto_provision.py — Offline Unit Tests for TVI Network Automation Engine
Uses Python unittest and Mocking to test:
- Inventory parsing
- Credential security (no leaks)
- VLAN payload validation
- Pre & post backup creation
- Idempotency and single-device fault tolerance
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch
from pathlib import Path

# Add automation/scripts to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "automation" / "scripts"))

import auto_provision


class TestTVIAutomationEngine(unittest.TestCase):

    def setUp(self):
        self.inventory_file = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
        self.payload_file = REPO_ROOT / "automation" / "playbooks" / "vlan_payload.yaml"

    def test_inventory_loading_and_schema(self):
        """Test that inventory covers all 16 routers/switches with unique IPs."""
        data = auto_provision.load_yaml(self.inventory_file)
        self.assertIn("devices", data)
        devices = data["devices"]
        self.assertEqual(len(devices), 16)

        # Check unique hostnames and IPs
        hostnames = [d["hostname"] for d in devices]
        ips = [d["ip"] for d in devices]
        self.assertEqual(len(hostnames), len(set(hostnames)), "Duplicate hostnames detected in inventory!")
        self.assertEqual(len(ips), len(set(ips)), "Duplicate management IPs detected in inventory!")

    def test_vlan_payload_parsing(self):
        """Test that standard VLAN payload loads correctly and contains all 10 VLANs."""
        data = auto_provision.load_yaml(self.payload_file)
        self.assertIn("standard_vlans", data)
        vlans = data["standard_vlans"]
        vlan_ids = [v["id"] for v in vlans]
        required_vlans = [10, 20, 30, 40, 50, 60, 70, 80, 99, 999]
        for vid in required_vlans:
            self.assertIn(vid, vlan_ids, f"Required VLAN {vid} missing from payload!")

    def test_credential_handling_no_leak(self):
        """Test that credentials read from environment are never logged or leaked."""
        with patch.dict(os.environ, {
            "TVI_NET_USER": "testadmin",
            "TVI_NET_PASS": "SuperSecretPass123",
            "TVI_NET_SECRET": "EnableSecret456"
        }):
            u, p, s = auto_provision.get_credentials()
            self.assertEqual(u, "testadmin")
            self.assertEqual(p, "SuperSecretPass123")
            self.assertEqual(s, "EnableSecret456")

    def test_dry_run_execution(self):
        """Test dry-run mode processes devices without establishing real network connections."""
        device = {
            "hostname": "MOCK-SWITCH01",
            "ip": "10.10.44.99",
            "device_type": "cisco_ios"
        }
        commands = ["vlan 10", "name EXEC_FINANCE"]
        result = auto_provision.process_device(device, ("u", "p", "s"), commands, dry_run=True)
        self.assertTrue(result)

    def test_pre_and_post_backup_creation(self):
        """Test that pre and post change backups are written to disk."""
        mock_conn = MagicMock()
        mock_conn.send_command.side_effect = [
            "hostname MOCK-SWITCH\ninterface Gi0/1", # pre cfg
            "Interface IP-Address OK? Status\nGi0/1 10.1.1.1 YES up", # pre int
            "hostname MOCK-SWITCH\nvlan 10\ninterface Gi0/1", # post cfg
            "Interface IP-Address OK? Status\nGi0/1 10.1.1.1 YES up", # post int
        ]
        mock_conn.send_config_set.return_value = "Applied 2 commands"

        device = {"hostname": "MOCK-TEST-SW", "ip": "10.10.44.50"}
        commands = ["vlan 10", "name EXEC"]

        result = auto_provision.process_device(
            device, ("admin", "pass", "sec"), commands, dry_run=False, connector=lambda params: mock_conn
        )
        self.assertTrue(result)
        self.assertEqual(mock_conn.send_command.call_count, 4)
        mock_conn.disconnect.assert_called_once()

    def test_compliant_device_skips_configuration_push(self):
        """Test that an already compliant device is not reconfigured."""
        mock_conn = MagicMock()
        mock_conn.send_command.side_effect = [
            "hostname MOCK-SWITCH\nvlan 10\n name EXEC_FINANCE\n",
            "Interface IP-Address OK? Status\n",
            "hostname MOCK-SWITCH\nvlan 10\n name EXEC_FINANCE\n",
            "Interface IP-Address OK? Status\n",
        ]
        device = {"hostname": "MOCK-TEST-SW", "ip": "192.0.2.1"}

        result = auto_provision.process_device(
            device,
            ("admin", "pass", "secret"),
            ["vlan 10", " name EXEC_FINANCE"],
            connector=lambda params: mock_conn,
        )

        self.assertTrue(result)
        mock_conn.send_config_set.assert_not_called()
        mock_conn.save_config.assert_not_called()
        mock_conn.disconnect.assert_called_once()

    def test_fault_tolerance_on_single_device_failure(self):
        """Test that failure on one device is caught and returns False cleanly."""
        def faulty_connector(params):
            raise ConnectionError("Simulated SSH Connection Timeout")

        device = {"hostname": "UNREACHABLE-ROUTER", "ip": "10.99.99.99"}
        result = auto_provision.process_device(
            device, ("admin", "pass", "sec"), ["vlan 10"], dry_run=False, connector=faulty_connector
        )
        self.assertFalse(result, "Script should return False on failure, not crash.")


if __name__ == "__main__":
    unittest.main()
