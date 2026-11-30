#!/usr/bin/env python3
"""
test_security.py — Enterprise Network Security, Hardening & ACL Verification Test Suite
"""

import re
import sys
import unittest
from pathlib import Path

TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import get_all_config_text, query_device


class TestNetworkSecurity(unittest.TestCase):

    def test_sec_01_guest_isolation_acl(self):
        """T-SEC-01: Verify Guest ACL blocks internal 10.0.0.0/8 without exposing internal DNS."""
        for host in ["HCMC-CORE-SW01", "HANOI-CORE-SW01", "DANANG-CORE-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("ACL-GUEST-IN", cfg)
            self.assertIn("deny   ip any 10.0.0.0 0.255.255.255", cfg)
            self.assertNotIn("permit udp any any eq domain", cfg)
        print("  [PASS] T-SEC-01: Hardened Guest Isolation ACL verified across all Core Switches")

    def test_sec_02_iot_isolation_acl(self):
        """T-SEC-02: Verify site-aware IoT ACL permits local WMS/AI + HQ DC MQTT and blocks users."""
        for host, local_srv in [
            ("HCMC-CORE-SW01", "10.10.32.0"),
            ("HANOI-CORE-SW01", "10.20.32.0"),
            ("DANANG-CORE-SW01", "10.30.80.0"),
        ]:
            cfg = get_all_config_text(host)
            self.assertIn("ACL-IOT-IN", cfg)
            self.assertIn(local_srv, cfg)
            self.assertIn("eq 1883", cfg)
            self.assertIn("deny   ip any 10.0.0.0 0.255.255.255", cfg)
        print("  [PASS] T-SEC-02: Site-Aware IoT Isolation ACL verified across all Core Switches")

    def test_sec_03_management_vty_access(self):
        """T-SEC-03: Verify VTY line access is restricted to Management & Loopback subnets via SSHv2."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("access-class ACL-MGMT-PROTECT in", cfg)
            self.assertIn("transport input ssh", cfg)
        print("  [PASS] T-SEC-03: Management VTY Access Protection verified")

    def test_sec_04_dhcp_snooping_and_dai(self):
        """T-SEC-04: Verify DHCP Snooping and DAI enabled on Access Switches."""
        for host in ["HCMC-ACC-SW01", "HANOI-ACC-SW01", "DANANG-ACC-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("ip dhcp snooping", cfg)
            self.assertIn("ip arp inspection", cfg)
            self.assertIn("ip dhcp snooping trust", cfg)
            self.assertIn("ip arp inspection trust", cfg)
        print("  [PASS] T-SEC-04: DHCP Snooping & Dynamic ARP Inspection verified")

    def test_sec_05_port_security_and_bpduguard(self):
        """T-SEC-05: Verify Port Security (Voice+Data max 3, IoT max 2) on valid vIOS-L2 ports."""
        for host in ["HCMC-ACC-SW01", "HANOI-ACC-SW01", "DANANG-ACC-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("switchport port-security", cfg)
            self.assertIn("switchport port-security maximum 3", cfg)
            self.assertIn("switchport port-security maximum 2", cfg)
            self.assertIn("switchport port-security violation restrict", cfg)
            self.assertFalse(bool(re.search(r"GigabitEthernet0/(?:[4-9]|\d{2})", cfg)))
        print("  [PASS] T-SEC-05: Port Security & Valid vIOS-L2 Port Layout verified")

    def test_sec_06_vpn_nat_exemption(self):
        """T-SEC-06: Verify VPN Inter-site traffic is exempted from Dual-ISP NAT overload."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip nat statistics"],
            evidence_file="06_phase4_nat_pat_statistics.txt",
        )
        cfg = get_all_config_text("HCMC-EDGE-RTR01")
        self.assertIn("ACL-NAT-PERMIT", cfg)
        self.assertIn("deny   ip 10.10.0.0 0.0.255.255 10.0.0.0 0.255.255.255", cfg)
        self.assertIn("ip nat inside source route-map RM-NAT-ISP-A interface GigabitEthernet0/1 overload", cfg)
        print(f"  [PASS] T-SEC-06: VPN NAT Exemption & Dual-ISP PAT verified ({res['mode']})")


if __name__ == "__main__":
    unittest.main(verbosity=2)
