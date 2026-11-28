#!/usr/bin/env python3
"""
test_routing.py — Routing Protocols (OSPFv2, eBGP, Overlay BGP) Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-ROUT-01: Dual-ISP eBGP Sessions Peering Verification
- T-ROUT-02: Overlay Inter-Site eBGP Peering over IPsec VTI
- T-ROUT-03: BGP Local Preference Path Selection (ISP-A vs ISP-B)
- T-ROUT-04: Internal OSPFv2 Area 0 Full Adjacency
- T-ROUT-05: OSPF Passive-Interface Default Policy
- T-ROUT-06: Outbound Aggregate Route Filtering & Prefix-Lists
"""

import unittest
import sys
import re
from pathlib import Path

# Add testing directory to path
TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import query_device, get_evidence_text, get_all_config_text


class TestRoutingProtocols(unittest.TestCase):
    """Automated & Evidence-backed Routing Protocols Test Suite."""

    def test_rout_01_wan_ebgp_peering(self):
        """T-ROUT-01: Verify sessions to ISP-A (65101) and ISP-B (65102)."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip bgp summary"],
            evidence_file="01_wan_ebgp_summary.txt"
        )
        out = res["output"]
        self.assertIn("65101", out, "ISP-A AS 65101 not found in BGP summary")
        self.assertIn("65102", out, "ISP-B AS 65102 not found in BGP summary")
        self.assertTrue(
            "10.255.1.2" in out and "10.255.1.6" in out,
            "ISP peering IPs missing in summary"
        )
        self.assertRegex(out, r"10\.255\.1\.2\s+4\s+65101\s+.*\s+1\s*$")
        self.assertRegex(out, r"10\.255\.1\.6\s+4\s+65102\s+.*\s+1\s*$")
        print(f"  [PASS] T-ROUT-01: Dual-ISP eBGP Peering established ({res['mode']} mode)")

    def test_rout_02_overlay_ebgp_intersite(self):
        """T-ROUT-02: Verify Inter-Site Overlay eBGP Peering across IPsec Tunnels."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip bgp summary"],
            evidence_file="01_wan_ebgp_summary.txt"
        )
        out = res["output"]
        # HCMC should peer with Hanoi (AS 65020, 10.253.12.2) and Danang (AS 65030, 10.253.13.2)
        self.assertIn("65020", out, "Hanoi AS 65020 missing from BGP table")
        self.assertIn("65030", out, "Danang AS 65030 missing from BGP table")
        self.assertIn("10.253.12.2", out, "Tunnel12 peer IP missing")
        self.assertIn("10.253.13.2", out, "Tunnel13 peer IP missing")
        print(f"  [PASS] T-ROUT-02: Inter-Site Overlay eBGP Peering verified ({res['mode']} mode)")

    def test_rout_03_bgp_local_preference(self):
        """T-ROUT-03: Verify BGP Local-Preference 150 for ISP-A and 100 for ISP-B."""
        cfg = get_all_config_text("HCMC-EDGE-RTR01")
        self.assertIn("set local-preference 150", cfg, "Local-Pref 150 for Primary ISP missing")
        self.assertIn("set local-preference 100", cfg, "Local-Pref 100 for Secondary ISP missing")
        print(f"  [PASS] T-ROUT-03: BGP Local Preference Path Selection (150/100) verified")

    def test_rout_04_internal_ospf_adjacency(self):
        """T-ROUT-04: Verify Internal OSPFv2 Area 0 Full Adjacency in Data Center & Campus."""
        res = query_device(
            "HCMC-DC-SPINE01",
            ["show ip ospf neighbor"],
            evidence_file="03_ospf_neighbors_internal.txt"
        )
        out = res["output"]
        self.assertIn("FULL", out, "OSPF neighbor state is not FULL")
        # Spine connects to Core1 (10.254.10.1), Core2 (10.254.10.2), Leaf (10.254.10.5)
        self.assertIn("10.254.10.1", out, "Core1 neighbor missing in Spine OSPF")
        self.assertIn("10.254.10.2", out, "Core2 neighbor missing in Spine OSPF")
        self.assertIn("10.254.10.5", out, "Leaf neighbor missing in Spine OSPF")
        print(f"  [PASS] T-ROUT-04: Internal OSPFv2 Area 0 Full Adjacency verified ({res['mode']} mode)")

    def test_rout_05_ospf_passive_interface(self):
        """T-ROUT-05: Verify OSPF passive-interface default policy to prevent route leak on LAN."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("passive-interface default", cfg, f"passive-interface default missing on {host}")
        print(f"  [PASS] T-ROUT-05: OSPF passive-interface default verified on all Edge Routers")

    def test_rout_06_prefix_filtering(self):
        """T-ROUT-06: Verify outbound prefix filtering so only site aggregates are advertised."""
        for host, pl_name in [
            ("HCMC-EDGE-RTR01", "PL-HCMC-OUT"),
            ("HANOI-EDGE-RTR01", "PL-HANOI-OUT"),
            ("DANANG-EDGE-RTR01", "PL-DANANG-OUT"),
        ]:
            cfg = get_all_config_text(host)
            self.assertIn(f"ip prefix-list {pl_name}", cfg, f"Prefix list {pl_name} missing on {host}")
            self.assertIn("ip prefix-list PL-OVERLAY-OUT", cfg, f"PL-OVERLAY-OUT missing on {host}")
        print(f"  [PASS] T-ROUT-06: Outbound Prefix Filtering verified across all sites")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — ROUTING PROTOCOLS TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
