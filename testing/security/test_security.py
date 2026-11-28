#!/usr/bin/env python3
"""
test_security.py — Enterprise Network Security, Hardening & ACL Verification Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-SEC-01: Guest Network Isolation ACL (Deny RFC1918 Private Subnets)
- T-SEC-02: IoT Network Isolation ACL (Deny Corporate/Internal, Permit MQTT/DC)
- T-SEC-03: Management VTY Access Restriction (SSH restricted to Mgt Subnet)
- T-SEC-04: DHCP Snooping & Dynamic ARP Inspection (DAI) Hardening
- T-SEC-05: Port Security & Spanning-Tree BPDU Guard on Edge Ports
- T-SEC-06: VPN Traffic Exemption from Internet NAT/PAT Overload
"""

import unittest
import sys
from pathlib import Path

# Add testing directory to path
TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import query_device, get_evidence_text, get_all_config_text


class TestNetworkSecurity(unittest.TestCase):
    """Network Security, Segmentation and Switch Hardening Test Suite."""

    def test_sec_01_guest_isolation_acl(self):
        """T-SEC-01: Verify Guest ACL blocks access to internal 10.0.0.0/8 subnets."""
        for host in ["HCMC-CORE-SW01", "HANOI-CORE-SW01", "DANANG-CORE-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("ACL-GUEST-IN", cfg)
            self.assertIn("deny   ip any 10.0.0.0 0.255.255.255", cfg)
            self.assertIn("permit ip any any", cfg)
            self.assertIn("ACL-GUEST-IN", cfg)
        print("  [PASS] T-SEC-01: Guest Isolation ACL verified across all Core Switches")

    def test_sec_02_iot_isolation_acl(self):
        """T-SEC-02: Verify IoT ACL blocks internal user subnets and permits MQTT/DC access."""
        for host in ["HCMC-CORE-SW01", "HANOI-CORE-SW01", "DANANG-CORE-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("ACL-IOT-IN", cfg)
            # Must permit MQTT port 1883
            self.assertIn("eq 1883", cfg)
            # Must deny internal subnets
            self.assertIn("deny   ip any 10.0.0.0 0.255.255.255", cfg)
            self.assertIn("ACL-IOT-IN", cfg)
        print("  [PASS] T-SEC-02: IoT Isolation ACL verified across all Core Switches")

    def test_sec_03_management_vty_access(self):
        """T-SEC-03: Verify VTY line access is strictly locked to Management subnets."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("access-class", cfg)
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
        """T-SEC-05: Verify Port Security (max 2 MACs) and BPDU Guard on user access ports."""
        for host in ["HCMC-ACC-SW01", "HANOI-ACC-SW01", "DANANG-ACC-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("switchport port-security", cfg)
            self.assertIn("switchport port-security maximum 2", cfg)
            self.assertIn("switchport port-security violation restrict", cfg)
            self.assertIn("spanning-tree bpduguard enable", cfg)
        print("  [PASS] T-SEC-05: Port Security & BPDU Guard verified on Access Switches")

    def test_sec_06_vpn_nat_exemption(self):
        """T-SEC-06: Verify VPN Inter-site traffic is exempted from Internet NAT overload."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip nat statistics", "show ip nat translations"],
            evidence_file="06_phase4_nat_pat_statistics.txt"
        )
        out = res["output"]
        self.assertIn("PHASE 4 NAT/PAT & VPN BYPASS", out)
        self.assertIn("Outside interfaces", out)
        self.assertRegex(
            out,
            r"Total active translations:\s*[1-9]\d*",
            "No active NAT translations were captured; test internet PAT separately from VPN exemption.",
        )
        
        cfg = get_all_config_text("HCMC-EDGE-RTR01")
        self.assertIn("ACL-NAT-PERMIT", cfg)
        self.assertIn("deny   ip 10.10.0.0 0.0.255.255 10.0.0.0 0.255.255.255", cfg)
        print(f"  [PASS] T-SEC-06: VPN NAT Exemption & PAT Statistics verified ({res['mode']} mode)")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — NETWORK SECURITY TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
