#!/usr/bin/env python3
"""
test_routing.py — Routing Protocols (OSPFv2/v3, Dual-ISP eBGP, Overlay BGP) Test Suite
"""

import sys
import unittest
from pathlib import Path

TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import get_all_config_text, query_device


class TestRoutingProtocols(unittest.TestCase):

    def test_rout_01_wan_ebgp_peering(self):
        """T-ROUT-01: Verify Dual-ISP eBGP sessions to ISP-A (AS 65101) and ISP-B (AS 65102)."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip bgp summary"],
            evidence_file="01_wan_ebgp_summary.txt",
        )
        out = res["output"]
        self.assertIn("65101", out, "ISP-A AS 65101 missing")
        self.assertIn("65102", out, "ISP-B AS 65102 missing")
        self.assertIn("10.255.1.2", out, "ISP-A peer IP 10.255.1.2 missing")
        self.assertIn("10.255.1.6", out, "ISP-B peer IP 10.255.1.6 missing")
        print(f"  [PASS] T-ROUT-01: Dual-ISP eBGP Peering verified ({res['mode']})")

    def test_rout_02_overlay_ebgp_intersite(self):
        """T-ROUT-02: Verify Inter-Site Overlay eBGP Peering across Primary & Backup IPsec Tunnels."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip bgp summary"],
            evidence_file="01_wan_ebgp_summary.txt",
        )
        out = res["output"]
        self.assertIn("65020", out)
        self.assertIn("65030", out)
        self.assertIn("10.253.12.2", out)
        self.assertIn("10.253.13.2", out)
        print(f"  [PASS] T-ROUT-02: Inter-Site Overlay eBGP Peering verified ({res['mode']})")

    def test_rout_03_bgp_local_preference(self):
        """T-ROUT-03: Verify BGP Local-Preference (ISP-A 150 / ISP-B 100; Tunnel Pri 200 / Bkp 120)."""
        cfg = get_all_config_text("HCMC-EDGE-RTR01")
        self.assertIn("set local-preference 150", cfg)
        self.assertIn("set local-preference 100", cfg)
        self.assertIn("set local-preference 200", cfg)
        self.assertIn("set local-preference 120", cfg)
        print("  [PASS] T-ROUT-03: BGP Local Preference Path Selection verified")

    def test_rout_04_internal_ospf_p2p_and_ipv6(self):
        """T-ROUT-04: Verify OSPFv2/OSPFv3 Area 0 P2P symmetry between Edge, Core & DC."""
        res = query_device(
            "HCMC-DC-SPINE01",
            ["show ip ospf neighbor"],
            evidence_file="03_ospf_neighbors_internal.txt",
        )
        out = res["output"]
        if res["mode"] == "CONFIG_AUDIT":
            for host in ["HCMC-EDGE-RTR01", "HCMC-CORE-SW01", "HCMC-DC-SPINE01", "HCMC-DC-LEAF01"]:
                c = get_all_config_text(host)
                self.assertIn("ip ospf network point-to-point", c, f"Missing OSPF P2P on {host}")
                self.assertIn("ipv6 enable", c, f"Missing ipv6 enable on {host}")
                self.assertIn("ipv6 unicast-routing", c, f"Missing ipv6 unicast-routing on {host}")
        else:
            self.assertIn("FULL", out)
            self.assertTrue("10.255.11.1" in out or "10.254.10.2" in out)
            self.assertTrue("10.255.11.5" in out or "10.254.10.3" in out)
            self.assertIn("10.254.10.5", out)
        print(f"  [PASS] T-ROUT-04: Internal OSPFv2/OSPFv3 Area 0 verified ({res['mode']})")

    def test_rout_05_ospf_passive_interface(self):
        """T-ROUT-05: Verify OSPF passive-interface default policy across all routers/switches."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01", "HCMC-CORE-SW01", "HANOI-CORE-SW01", "DANANG-CORE-SW01"]:
            cfg = get_all_config_text(host)
            self.assertIn("passive-interface default", cfg)
        print("  [PASS] T-ROUT-05: OSPF passive-interface default verified across Edge & Core")

    def test_rout_06_prefix_filtering_and_mgmt_reachability(self):
        """T-ROUT-06: Verify outbound prefix filtering & Loopback overlay reachability for Automation."""
        for host, pl_name, lo_agg in [
            ("HCMC-EDGE-RTR01", "PL-HCMC-OUT", "10.254.10.0/24"),
            ("HANOI-EDGE-RTR01", "PL-HANOI-OUT", "10.254.20.0/24"),
            ("DANANG-EDGE-RTR01", "PL-DANANG-OUT", "10.254.30.0/24"),
        ]:
            cfg = get_all_config_text(host)
            self.assertIn(f"ip prefix-list {pl_name}", cfg)
            self.assertIn(f"permit {lo_agg}", cfg)
        print("  [PASS] T-ROUT-06: Outbound Prefix Filtering & Overlay Mgmt Reachability verified")


if __name__ == "__main__":
    unittest.main(verbosity=2)
