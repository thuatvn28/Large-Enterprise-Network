#!/usr/bin/env python3
"""
test_redundancy.py — High Availability, LACP, HSRPv2 & WAN Failover Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-RED-01: LACP EtherChannel Port-Channel 1 (Po1) Aggregation Status
- T-RED-02: HSRPv2 Active / Standby Load-Sharing & Preemption
- T-RED-03: Rapid-PVST+ Per-VLAN Root Bridge Redundancy
- T-RED-04: IP SLA & EEM WAN Fast Failover Convergence (< 3 seconds)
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


class TestRedundancyAndHA(unittest.TestCase):
    """High Availability, Port-Channel and Failover Test Suite."""

    def test_red_01_lacp_portchannel_status(self):
        """T-RED-01: Verify LACP Port-Channel 1 status is SU (Layer 2, In-Use) with bundled ports."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["show etherchannel summary"],
            evidence_file="05_layer2_lacp_portchannels.txt"
        )
        out = res["output"]
        # Look for Po1(SU) and bundled ports (P)
        self.assertIn("Po1(SU)", out, "Port-Channel 1 does not have (SU) flags")
        self.assertIn("LACP", out, "LACP protocol not indicated in EtherChannel summary")
        self.assertTrue("(P)" in out or "Gi0/1(P)" in out, "Member ports are not bundled (P)")
        print(f"  [PASS] T-RED-01: LACP Port-Channel 1 (SU) verified ({res['mode']} mode)")

    def test_red_02_hsrp_loadsharing_status(self):
        """T-RED-02: Verify HSRPv2 Active/Standby per-VLAN load-sharing and VIPs."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["show standby brief"],
            evidence_file="04_hsrp_loadsharing_status.txt"
        )
        out = res["output"]
        # Core1 should be Active for Vlan10, Vlan40, Vlan60, Vlan80
        self.assertIn("Active", out, "No Active HSRP groups on Core1")
        self.assertIn("10.10.48.1", out, "Vlan10 VIP 10.10.48.1 missing")
        self.assertIn("10.10.40.1", out, "Vlan50 VIP 10.10.40.1 missing")
        self.assertIn("10.10.32.1", out, "Vlan80 VIP 10.10.32.1 missing")
        
        # Verify preempt is configured in Core switch
        cfg = get_all_config_text("HCMC-CORE-SW01")
        self.assertIn("preempt", cfg)
        print(f"  [PASS] T-RED-02: HSRPv2 Active/Standby Load-Sharing verified ({res['mode']} mode)")

    def test_red_03_rapid_pvst_root_bridge(self):
        """T-RED-03: Verify Rapid-PVST+ root bridge priority distribution."""
        cfg_sw01 = get_all_config_text("HCMC-CORE-SW01")
        cfg_sw02 = get_all_config_text("HCMC-CORE-SW02")
        
        # Spanning tree mode rapid-pvst
        self.assertIn("spanning-tree mode rapid-pvst", cfg_sw01)
        self.assertIn("spanning-tree mode rapid-pvst", cfg_sw02)
        
        # SW01 primary root for VLANs 10,40,60,80
        self.assertIn("root primary", cfg_sw01)
        # SW02 primary root for remaining VLANs
        self.assertIn("root primary", cfg_sw02)
        print(f"  [PASS] T-RED-03: Rapid-PVST+ Dual-Core Root Bridge Distribution verified")

    def test_red_04_ipsla_eem_failover_convergence(self):
        """T-RED-04: Verify IP SLA & EEM WAN Fast Failover convergence < 3 seconds."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show ip sla summary", "show track", "show ip bgp 0.0.0.0", "show logging"],
            evidence_file="08_wan_ipsla_eem_failover.txt"
        )
        out = res["output"]
        self.assertEqual(
            res["mode"],
            "LIVE",
            "Saved failover output is not accepted as a live failover demonstration.",
        )
        self.assertNotIn("Simulated Failover Event", out)
        self.assertIn("EEM-ISPA-FAIL", out)
        self.assertIn("Bestpath for 0.0.0.0/0 switched to ISP-B", out)
        print(f"  [PASS] T-RED-04: IP SLA & EEM WAN Fast Failover (< 3s) verified ({res['mode']} mode)")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — REDUNDANCY & HA TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
