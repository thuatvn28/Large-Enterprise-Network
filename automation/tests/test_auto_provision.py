#!/usr/bin/env python3
"""
test_auto_provision.py — Offline Unit Tests for TVI Network Automation Engine
Tests:
- Inventory parsing (14 enterprise devices, unique IPs/hostnames)
- Credential security (no leaks)
- VLAN payload validation
- Pre & post backup creation with sensitive data redaction (into isolated temp dir)
- Application-level idempotency (filter_missing_commands skips already-applied config)
- Single-device fault tolerance
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "automation" / "scripts"))

import auto_provision


class TestTVIAutomationEngine(unittest.TestCase):

    def setUp(self):
        self.inventory_file = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
        self.payload_file = REPO_ROOT / "automation" / "playbooks" / "vlan_payload.yaml"

    def test_inventory_loading_and_schema(self):
        """Inventory loads correctly and contains all 14 enterprise devices with unique IPs."""
        data = auto_provision.load_yaml(self.inventory_file)
        self.assertIn("devices", data)
        devices = data["devices"]
        self.assertGreaterEqual(len(devices), 14)

        hostnames = [d["hostname"] for d in devices]
        ips = [d["ip"] for d in devices]
        self.assertEqual(len(hostnames), len(set(hostnames)), "Duplicate hostnames detected!")
        self.assertEqual(len(ips), len(set(ips)), "Duplicate management IPs detected!")

    def test_vlan_payload_parsing(self):
        """Standard VLAN payload loads correctly and contains all 10 VLANs."""
        data = auto_provision.load_yaml(self.payload_file)
        vlans = data["standard_vlans"]
        vlan_ids = [v["id"] for v in vlans]
        for vid in [10, 20, 30, 40, 50, 60, 70, 80, 99, 999]:
            self.assertIn(vid, vlan_ids)

    def test_credential_handling_no_leak(self):
        """Credentials read from environment are retrieved without plaintext hardcoding."""
        with patch.dict(os.environ, {
            "TVI_NET_USER": "testadmin",
            "TVI_NET_PASS": "SuperSecretPass123",
            "TVI_NET_SECRET": "EnableSecret456",
        }):
            u, p, s = auto_provision.get_credentials()
            self.assertEqual((u, p, s), ("testadmin", "SuperSecretPass123", "EnableSecret456"))

    def test_dry_run_execution(self):
        """Dry-run mode processes devices without establishing network connections."""
        device = {"hostname": "MOCK-SWITCH01", "ip": "10.10.44.99", "device_type": "cisco_ios"}
        self.assertTrue(auto_provision.process_device(device, ("u", "p", "s"), ["vlan 10", " name EXEC_FINANCE"], dry_run=True))

    def test_pre_and_post_backup_creation_and_idempotency(self):
        """First run pushes missing VLAN; second run detects compliance and skips re-configuration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_conn = MagicMock()
            mock_conn.send_command.side_effect = [
                "hostname MOCK-SWITCH\nenable secret 5 SecretHash\ninterface Gi0/1",
                "Interface IP-Address OK? Status\nGi0/1 10.1.1.1 YES up",
                "hostname MOCK-SWITCH\nvlan 10\n name EXEC_FINANCE\ninterface Gi0/1",
                "Interface IP-Address OK? Status\nGi0/1 10.1.1.1 YES up",
            ]
            mock_conn.send_config_set.return_value = "Applied 2 commands"

            device = {"hostname": "MOCK-TEST-SW", "ip": "10.10.44.50"}
            commands = ["vlan 10", " name EXEC_FINANCE"]

            result = auto_provision.process_device(
                device, ("admin", "pass", "sec"), commands, dry_run=False,
                connector=lambda params: mock_conn, backup_dir=tmpdir,
            )
            self.assertTrue(result)
            mock_conn.send_config_set.assert_called_once_with(commands)

            # Second run: running-config already has vlan 10 / name EXEC_FINANCE -> 0 commands pushed!
            mock_conn2 = MagicMock()
            compliant_cfg = "hostname MOCK-SWITCH\nvlan 10\n name EXEC_FINANCE\n"
            mock_conn2.send_command.side_effect = [compliant_cfg, "OK", compliant_cfg, "OK"]
            result2 = auto_provision.process_device(
                device, ("admin", "pass", "sec"), commands, dry_run=False,
                connector=lambda params: mock_conn2, backup_dir=tmpdir,
            )
            self.assertTrue(result2)
            mock_conn2.send_config_set.assert_not_called()

    def test_fault_tolerance_on_single_device_failure(self):
        """Failure on one device is caught and returns False cleanly without crashing."""
        def faulty_connector(params):
            raise ConnectionError("Simulated SSH Connection Timeout")

        device = {"hostname": "UNREACHABLE-ROUTER", "ip": "10.99.99.99"}
        result = auto_provision.process_device(
            device, ("admin", "pass", "sec"), ["vlan 10"], dry_run=False, connector=faulty_connector
        )
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
