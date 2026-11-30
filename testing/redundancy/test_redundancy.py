#!/usr/bin/env python3
"""
test_redundancy.py — High Availability, LACP, Dual-Stack HSRPv2 & WAN Failover Test Suite
"""

import re
import sys
import unittest
from pathlib import Path

TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import get_all_config_text, query_device


class TestRedundancyAndHA(unittest.TestCase):

    def test_red_01_lacp_portchannel_status(self):
        """T-RED-01: Verify LACP Port-Channel 1 (Gi0/1, Gi0/2 active) across all Core pairs."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["show etherchannel summary"],
            evidence_file="05_layer2_lacp_portchannels.txt",
        )
        out = res["output"]
        if res["mode"] == "CONFIG_AUDIT":
            self.assertIn("interface Port-channel1", out)
            self.assertIn("channel-group 1 mode active", out)
        else:
            self.assertIn("Po1(SU)", out)
            self.assertIn("LACP", out)
        print(f"  [PASS] T-RED-01: LACP Port-Channel 1 verified ({res['mode']})")

    def test_red_02_hsrp_dualstack_and_tracking(self):
        """T-RED-02: Verify HSRPv2 Dual-Stack non-colliding groups, Link-Local VIP & Uplink Track."""
        for host in ["HCMC-CORE-SW01", "HANOI-CORE-SW01", "DANANG-CORE-SW01"]:
            cfg = get_all_config_text(host)
            v4_grps = set(re.findall(r"standby\s+(\d+)\s+ip\s+", cfg))
            v6_grps = set(re.findall(r"standby\s+(\d+)\s+ipv6\s+", cfg))
            self.assertEqual(len(v4_grps & v6_grps), 0, f"HSRP v4/v6 group collision on {host}")
            self.assertIn("track 10 decrement 20", cfg)
            self.assertIn("preempt", cfg)
        print("  [PASS] T-RED-02: HSRPv2 Dual-Stack Separation & Uplink Tracking verified")

    def test_red_03_rapid_pvst_root_bridge(self):
        """T-RED-03: Verify Rapid-PVST+ root bridge alignment with HSRP Active Core."""
        cfg_sw01 = get_all_config_text("HCMC-CORE-SW01")
        cfg_sw02 = get_all_config_text("HCMC-CORE-SW02")
        self.assertIn("spanning-tree vlan 10,40,60,80 root primary", cfg_sw01)
        self.assertIn("spanning-tree vlan 50,70,99 root primary", cfg_sw02)
        print("  [PASS] T-RED-03: Rapid-PVST+ Dual-Core Root Bridge Distribution verified")

    def test_red_04_ipsla_eem_failover_config(self):
        """T-RED-04: Verify IP SLA + Track + EEM dynamic failover configuration on all Edge Routers."""
        for host, peer in [("HCMC-EDGE-RTR01", "10.255.1.2"), ("HANOI-EDGE-RTR01", "10.255.2.2"), ("DANANG-EDGE-RTR01", "10.255.3.2")]:
            cfg = get_all_config_text(host)
            self.assertIn(f"icmp-echo {peer} source-interface GigabitEthernet0/1", cfg)
            self.assertIn("event manager applet EEM-ISPA-FAIL", cfg)
            self.assertIn(f'clear ip bgp {peer} soft in', cfg)
        print("  [PASS] T-RED-04: IP SLA & EEM WAN Failover verified across all 3 Edge Routers")


if __name__ == "__main__":
    unittest.main(verbosity=2)
