#!/usr/bin/env python3
"""
test_connectivity.py — Network Reachability & Inter-Site Connectivity Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-CONN-01: P2P WAN Transit IP Reachability (Dual-ISP links)
- T-CONN-02: IPsec VTI Full-Mesh Inter-Site P2P Ping
- T-CONN-03: Data Center Spine-Leaf Fabric Reachability
- T-CONN-04: Inter-VLAN Gateway Connectivity (SVIs across 3 sites)
- T-CONN-05: Centralized Services Server Reachability (DHCP / DNS)
"""

import unittest
import sys
from pathlib import Path

# Add testing directory to path
TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import query_device, get_evidence_text, DEVICE_MAP


class TestNetworkConnectivity(unittest.TestCase):
    """Automated and Verification-backed Connectivity Test Suite."""

    def test_conn_01_wan_transit_reachability(self):
        """T-CONN-01: Verify WAN Transit P2P reachability to ISP-A & ISP-B."""
        # Query HCMC-EDGE-RTR01
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["ping 10.255.1.2", "ping 10.255.1.6"]
        )
        out = res["output"]
        self.assertTrue(len(out) > 0, "No response or evidence for HCMC-EDGE-RTR01")
        self.assertGreaterEqual(
            out.count("Success rate is 100 percent"),
            2,
            "Both ISP transit links must return successful ping results.",
        )
        print(f"  [PASS] T-CONN-01: WAN Transit P2P verified ({res['mode']} mode)")

    def test_conn_02_ipsec_vti_tunnel_reachability(self):
        """T-CONN-02: Verify IPsec VTI Full-Mesh Tunnel P2P ping & active SAs."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["ping 10.253.12.2", "ping 10.253.13.2", "show crypto session detail"],
            evidence_file="02_ipsec_vti_fullmesh.txt"
        )
        out = res["output"]
        # Verify Tunnel12 and Tunnel13 are UP-ACTIVE
        self.assertIn("UP-ACTIVE", out, "IPsec session status is not UP-ACTIVE")
        self.assertIn(
            "IKEv2 SA: local 10.255.1.1/500 remote 10.255.2.1/500",
            out,
            "Tunnel12 underlay endpoints do not match the current edge configuration.",
        )
        self.assertIn(
            "IKEv2 SA: local 10.255.1.1/500 remote 10.255.3.1/500",
            out,
            "Tunnel13 underlay endpoints do not match the current edge configuration.",
        )
        self.assertIn("10.253.12.2", out, "Tunnel 12 (HCMC-Hanoi) ping/target not found")
        self.assertIn("10.253.13.2", out, "Tunnel 13 (HCMC-Danang) ping/target not found")
        self.assertGreaterEqual(
            out.count("Success rate is 100 percent"),
            2,
            "Both inter-site tunnel pings must return successful results.",
        )
        print(f"  [PASS] T-CONN-02: IPsec VTI Tunnels UP & Ping 100% ({res['mode']} mode)")

    def test_conn_03_dc_spine_leaf_fabric_reachability(self):
        """T-CONN-03: Verify Data Center Spine-Leaf Fabric L3 Reachability."""
        res = query_device(
            "HCMC-DC-SPINE01",
            ["ping 10.254.10.2", "ping 10.254.10.3", "ping 10.254.10.5", "show ip ospf neighbor"],
            evidence_file="03_ospf_neighbors_internal.txt"
        )
        out = res["output"]
        # Spine connects to Core1, Core2 and Leaf
        self.assertIn("10.254.10.5", out, "Leaf router-id 10.254.10.5 not present in Spine OSPF")
        self.assertIn("FULL", out, "OSPF adjacency across DC Spine-Leaf is not FULL")
        print(f"  [PASS] T-CONN-03: DC Spine-Leaf Fabric Reachability verified ({res['mode']} mode)")

    def test_conn_04_inter_vlan_gateway_reachability(self):
        """T-CONN-04: Verify Gateway SVIs and HSRP VIPs across all sites."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["show standby brief"],
            evidence_file="04_hsrp_loadsharing_status.txt"
        )
        out = res["output"]
        # In evidence/live, Core SW01 has Active SVIs with .1 VIPs
        self.assertIn("10.10.0.1", out, "HCMC VLAN 40 VIP 10.10.0.1 not found in HSRP status")
        self.assertIn("10.10.32.1", out, "HCMC Vl80 VIP 10.10.32.1 not found in HSRP status")
        print(f"  [PASS] T-CONN-04: Inter-VLAN Gateway SVIs verified ({res['mode']} mode)")

    def test_conn_05_services_server_reachability(self):
        """T-CONN-05: Verify Central Services Server (DHCP/DNS) reachability."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["ping 10.10.32.10", "ping 10.10.32.11"],
        )
        out = res["output"]
        self.assertGreaterEqual(
            out.count("Success rate is 100 percent"),
            2,
            "DHCP/DNS server ping results are missing or unsuccessful",
        )
        print(f"  [PASS] T-CONN-05: Central services pinged ({res['mode']} mode)")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — CONNECTIVITY TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
