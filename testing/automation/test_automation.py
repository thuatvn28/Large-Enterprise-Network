#!/usr/bin/env python3
"""
test_automation.py — Network Automation Engine, Backup & Idempotency Test Suite
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
TESTING_DIR = REPO_ROOT / "testing"
AUTOMATION_SCRIPTS_DIR = REPO_ROOT / "automation" / "scripts"

for p in [str(TESTING_DIR), str(AUTOMATION_SCRIPTS_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from auto_provision import (
    filter_missing_commands,
    generate_baseline_commands,
    generate_vlan_commands,
    load_yaml,
    process_device,
)
from backup_configs import backup_device, mask_sensitive_data


class TestNetworkAutomation(unittest.TestCase):

    def setUp(self):
        self.inventory_file = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
        self.payload_file = REPO_ROOT / "automation" / "playbooks" / "vlan_payload.yaml"

    def test_auto_01_inventory_credential_security(self):
        """T-AUTO-01: Verify Inventory contains >=14 enterprise devices and ZERO plaintext secrets."""
        data = load_yaml(self.inventory_file)
        devices = data.get("devices", [])
        self.assertGreaterEqual(len(devices), 14)

        raw_text = self.inventory_file.read_text(encoding="utf-8")
        self.assertNotIn("password:", raw_text.lower())
        self.assertNotIn("secret:", raw_text.lower())
        print(f"  [PASS] T-AUTO-01: Inventory validation ({len(devices)} devices, 0 plaintext secrets)")

    def test_auto_02_baseline_and_vlan_payload(self):
        """T-AUTO-02: Verify safe named AAA VTY list and standard VLAN payload parsing."""
        payload = load_yaml(self.payload_file)
        b_cmds = generate_baseline_commands(payload)
        self.assertTrue(any("aaa authentication login TVI-VTY-AUTH local" in cmd for cmd in b_cmds))
        self.assertTrue(any("banner motd" in cmd for cmd in b_cmds))
        self.assertTrue(any("ntp server" in cmd for cmd in b_cmds))
        self.assertTrue(any("logging host" in cmd for cmd in b_cmds))

        v_cmds = generate_vlan_commands(payload)
        self.assertTrue(any("vlan 10" in cmd for cmd in v_cmds))
        self.assertTrue(any("vlan 99" in cmd for cmd in v_cmds))
        print("  [PASS] T-AUTO-02: Safe Named-AAA Baseline & Dynamic VLAN payload verified")

    def test_auto_03_backup_and_credential_masking(self):
        """T-AUTO-03: Verify configuration backup generation and sensitive credential redaction."""
        sample_config = (
            "username admin privilege 15 password 0 PlaintextPass123\n"
            "enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0\n"
            " pre-shared-key local VerySecretKey!\n"
        )
        masked = mask_sensitive_data(sample_config)
        self.assertNotIn("PlaintextPass123", masked)
        self.assertNotIn("VerySecretKey!", masked)
        self.assertIn("********", masked)

        with tempfile.TemporaryDirectory() as tmpdir:
            ok = backup_device("HCMC-EDGE-RTR01", "10.254.10.1", output_dir=tmpdir)
            self.assertTrue(ok)
            self.assertGreater(len(list(Path(tmpdir).glob("HCMC-EDGE-RTR01_*_backup.cfg"))), 0)
        print("  [PASS] T-AUTO-03: Automated Backup & Credential Masking verified")

    def test_auto_04_provisioning_idempotency(self):
        """T-AUTO-04: Verify filter_missing_commands skips already-configured VLANs/settings."""
        cmds = ["ntp server 10.10.32.11", "vlan 10", " name EXEC_FINANCE", "vlan 20", " name RND_ENGINEERING"]
        existing_cfg = "ntp server 10.10.32.11\n!\nvlan 10\n name EXEC_FINANCE\n!"
        delta = filter_missing_commands(cmds, existing_cfg)
        self.assertEqual(delta, ["vlan 20", " name RND_ENGINEERING"])
        self.assertEqual(filter_missing_commands(cmds, existing_cfg + "\nvlan 20\n name RND_ENGINEERING\n"), [])
        print("  [PASS] T-AUTO-04: Application-Level Provisioning Idempotency verified")

    def test_auto_05_fault_tolerance(self):
        """T-AUTO-05: Verify unreachable node does not crash automation execution."""
        unreachable_dev = {"hostname": "TEST-OFFLINE-NODE", "ip": "192.0.2.254", "device_type": "cisco_ios"}

        def mock_failing_connector(params):
            raise TimeoutError("Simulated timeout connecting to offline node")

        success = process_device(
            unreachable_dev, ("admin", "pass", "sec"), ["vlan 10"],
            dry_run=False, connector=mock_failing_connector,
        )
        self.assertFalse(success)
        print("  [PASS] T-AUTO-05: Node Fault Tolerance & Error Handling verified")


if __name__ == "__main__":
    unittest.main(verbosity=2)
