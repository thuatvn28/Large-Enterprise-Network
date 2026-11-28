#!/usr/bin/env python3
"""
test_automation.py — Network Automation Engine, Backup & Idempotency Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-AUTO-01: Inventory Validation & Credential Protection (Zero Hardcoding)
- T-AUTO-02: Baseline & Dynamic VLAN Configuration Payload Processing
- T-AUTO-03: Automated Configuration Backup & Sensitive Data Masking
- T-AUTO-04: Provisioning Idempotency & Safe Command Generation
- T-AUTO-05: Node Fault Tolerance & Timeout Handling
"""

import unittest
import os
import sys
import tempfile
import yaml
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add testing directory and automation scripts to path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
TESTING_DIR = REPO_ROOT / "testing"
AUTOMATION_SCRIPTS_DIR = REPO_ROOT / "automation" / "scripts"

for p in [str(TESTING_DIR), str(AUTOMATION_SCRIPTS_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from auto_provision import (
    load_yaml,
    generate_baseline_commands,
    generate_vlan_commands,
    process_device
)
import auto_provision
import backup_configs
from backup_configs import backup_device, mask_sensitive_data


class TestNetworkAutomation(unittest.TestCase):
    """Network Automation Framework & Tooling Test Suite."""

    def setUp(self):
        self.inventory_file = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
        self.payload_file = REPO_ROOT / "automation" / "playbooks" / "vlan_payload.yaml"
        self.backups_dir = REPO_ROOT / "automation" / "backups"

    def test_auto_01_inventory_credential_security(self):
        """T-AUTO-01: Verify all 16 network devices are inventoried without plaintext secrets."""
        self.assertTrue(self.inventory_file.exists(), "inventory.yaml does not exist")
        data = load_yaml(self.inventory_file)
        devices = data.get("devices", [])
        self.assertEqual(len(devices), 16, "Expected 16 routers and switches in enterprise inventory")
        
        # Verify no password or secret field in inventory file
        raw_text = self.inventory_file.read_text(encoding="utf-8")
        self.assertNotIn("password:", raw_text.lower(), "Found hardcoded password in inventory!")
        self.assertNotIn("secret:", raw_text.lower(), "Found hardcoded secret in inventory!")
        print(f"  [PASS] T-AUTO-01: Inventory validation ({len(devices)} devices, 0 plaintext secrets)")

    def test_auto_02_baseline_and_vlan_payload(self):
        """T-AUTO-02: Verify baseline settings and standard VLAN payload parsing."""
        self.assertTrue(self.payload_file.exists(), "vlan_payload.yaml does not exist")
        payload = load_yaml(self.payload_file)
        
        # Verify baseline commands (AAA, NTP, Syslog, Banner)
        b_cmds = generate_baseline_commands(payload)
        self.assertTrue(any("aaa new-model" in cmd for cmd in b_cmds))
        self.assertTrue(any("banner motd" in cmd for cmd in b_cmds))
        self.assertTrue(any("ntp server" in cmd for cmd in b_cmds))
        self.assertTrue(any("logging host" in cmd for cmd in b_cmds))
        
        # Verify VLAN commands
        v_cmds = generate_vlan_commands(payload)
        self.assertTrue(any("vlan 10" in cmd for cmd in v_cmds))
        self.assertTrue(any("vlan 99" in cmd for cmd in v_cmds))
        print("  [PASS] T-AUTO-02: Baseline & Dynamic VLAN configuration payload verified")

    def test_auto_03_backup_and_credential_masking(self):
        """T-AUTO-03: Verify configuration backup generation and sensitive credential redaction."""
        # Test password masking
        sample_config = """
        username admin privilege 15 password 0 PlaintextPass123
        enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
        crypto ikev2 keyring KR-WAN pre-shared-key local VerySecretKey!
        """
        masked = mask_sensitive_data(sample_config)
        self.assertNotIn("PlaintextPass123", masked, "Password not masked!")
        self.assertNotIn("VerySecretKey!", masked, "Pre-shared key not masked!")
        self.assertIn("********", masked, "Masking placeholder missing")

        mock_conn = MagicMock()
        mock_conn.send_command.side_effect = [
            sample_config,
            "Interface IP-Address OK? Status\nGi0/1 10.1.1.1 YES up",
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(backup_configs, "BACKUPS_DIR", Path(temp_dir)):
                ok = backup_device(
                    "MOCK-EDGE-RTR01",
                    "192.0.2.1",
                    creds=("admin", "pass", "secret"),
                    connector=lambda **params: mock_conn,
                )
                backups = list(Path(temp_dir).glob("MOCK-EDGE-RTR01_config_*.cfg"))
                interfaces = list(Path(temp_dir).glob("MOCK-EDGE-RTR01_interfaces_*.txt"))
                self.assertEqual(len(backups), 1)
                self.assertEqual(len(interfaces), 1)
                self.assertNotIn("PlaintextPass123", backups[0].read_text(encoding="utf-8"))

        self.assertTrue(ok, "Backup failed for HCMC-EDGE-RTR01")
        mock_conn.disconnect.assert_called_once()

        def fail_connector(**params):
            raise TimeoutError("Simulated SSH connection failure")

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(backup_configs, "BACKUPS_DIR", Path(temp_dir)):
                ok = backup_device(
                    "MOCK-OFFLINE-RTR",
                    "192.0.2.2",
                    creds=("admin", "pass", "secret"),
                    connector=fail_connector,
                )
                self.assertFalse(ok, "Unreachable devices must fail backup explicitly.")
                self.assertEqual(
                    list(Path(temp_dir).iterdir()),
                    [],
                    "Failed live backup must not create placeholder files.",
                )
        print("  [PASS] T-AUTO-03: Automated Backup & Credential Masking verified")

    def test_auto_04_provisioning_idempotency(self):
        """T-AUTO-04: Verify VLAN configuration generation is idempotent."""
        payload = load_yaml(self.payload_file)
        cmds_run1 = generate_vlan_commands(payload)
        cmds_run2 = generate_vlan_commands(payload)
        self.assertEqual(cmds_run1, cmds_run2, "Commands changed across subsequent runs!")
        current = "\n".join(
            f"vlan {vlan['id']}\n name {vlan['name']}"
            for vlan in payload["standard_vlans"]
        )
        self.assertEqual(
            auto_provision.generate_delta_commands(cmds_run1, current),
            [],
            "Compliant running config should produce no changes.",
        )
        print("  [PASS] T-AUTO-04: Provisioning Idempotency verified")

    def test_auto_06_provisioning_backups_redact_secrets(self):
        """T-AUTO-06: Verify provisioning backups redact plaintext credentials."""
        sample_config = (
            "username admin password 0 MockPlaintextSecret\n"
            "crypto ikev2 keyring KR-WAN\n"
            " pre-shared-key local MockPlaintextSecret\n"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(auto_provision, "BACKUPS_DIR", Path(temp_dir)):
                config_path, _ = auto_provision.save_backup(
                    "MOCK-EDGE-RTR01",
                    "PRE",
                    sample_config,
                    "Interface IP-Address OK? Status",
                )
                saved_config = config_path.read_text(encoding="utf-8")

        self.assertNotIn("MockPlaintextSecret", saved_config)
        self.assertIn("********", saved_config)
        print("  [PASS] T-AUTO-06: Provisioning Backup Secret Redaction verified")

    def test_auto_05_fault_tolerance(self):
        """T-AUTO-05: Verify unreachable node does not crash automation execution."""
        unreachable_dev = {
            "hostname": "TEST-OFFLINE-NODE",
            "ip": "192.0.2.254", # Non-routable TEST-NET
            "device_type": "cisco_ios"
        }
        def mock_failing_connector(params):
            raise TimeoutError("Simulated timeout connecting to offline node")

        # Run process_device with failing connector
        success = process_device(
            unreachable_dev,
            ("admin", "pass", "sec"),
            ["vlan 10"],
            dry_run=False,
            connector=mock_failing_connector
        )
        self.assertFalse(success, "Expected failure on unreachable node")
        print("  [PASS] T-AUTO-05: Node Fault Tolerance & Error Handling verified")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — AUTOMATION & BACKUP TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
