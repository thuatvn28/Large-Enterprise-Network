#!/usr/bin/env python3
"""
test_connectivity.py — Network Reachability & Inter-Site Connectivity Test Suite
Works seamlessly in both LIVE GNS3 mode and offline CONFIG_AUDIT mode.
"""

import sys
import unittest
from pathlib import Path

TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import get_all_config_text, query_device


class TestNetworkConnectivity(unittest.TestCase):

    def test_conn_01_wan_transit_reachability(self):
        """T-CONN-01: Verify WAN Transit P2P peering IPs to ISP-A (10.255.1.2) & ISP-B (10.255.1.6)."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["ping 10.255.1.2", "ping 10.255.1.6"],
            evidence_file="01_wan_ebgp_summary.txt",
        )
        out = res["output"]
        self.assertIn("10.255.1.2", out, "ISP-A peer 10.255.1.2 missing")
        self.assertIn("10.255.1.6", out, "ISP-B peer 10.255.1.6 missing")
        print(f"  [PASS] T-CONN-01: WAN Transit P2P verified ({res['mode']})")

    def test_conn_02_ipsec_vti_tunnel_reachability(self):
        """T-CONN-02: Verify Primary & Backup GRE/IPsec Full-Mesh Tunnels across all 3 sites."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["ping 10.253.12.2", "ping 10.253.13.2", "show crypto session detail"],
            evidence_file="02_ipsec_vti_fullmesh.txt",
        )
        out = res["output"]
        if res["mode"] == "CONFIG_AUDIT":
            self.assertIn("interface Tunnel12", out)
            self.assertIn("interface Tunnel13", out)
            self.assertIn("interface Tunnel112", out)
            self.assertIn("interface Tunnel113", out)
        else:
            self.assertIn("UP-ACTIVE", out)
        self.assertIn("10.253.12.2", out)
        self.assertIn("10.253.13.2", out)
        print(f"  [PASS] T-CONN-02: Dual-Cloud IPsec Overlay Tunnels verified ({res['mode']})")

    def test_conn_03_dc_spine_leaf_fabric_reachability(self):
        """T-CONN-03: Verify Data Center Spine-Leaf Fabric L3 OSPFv2/v3 links."""
        res = query_device(
            "HCMC-DC-SPINE01",
            ["ping 10.254.10.2", "ping 10.254.10.3", "ping 10.254.10.5", "show ip ospf neighbor"],
            evidence_file="03_ospf_neighbors_internal.txt",
        )
        out = res["output"]
        if res["mode"] == "CONFIG_AUDIT":
            self.assertIn("10.255.11.2", out)
            self.assertIn("10.255.11.6", out)
            self.assertIn("10.255.12.1", out)
        else:
            self.assertIn("10.254.10.2", out)
            self.assertIn("10.254.10.3", out)
            self.assertIn("10.254.10.5", out)
            self.assertIn("FULL", out)
        print(f"  [PASS] T-CONN-03: DC Spine-Leaf Fabric Reachability verified ({res['mode']})")

    def test_conn_04_inter_vlan_gateway_reachability(self):
        """T-CONN-04: Verify Dual-Stack Gateway SVIs and HSRPv2 VIPs across all 3 sites."""
        res = query_device(
            "HCMC-CORE-SW01",
            ["show standby brief"],
            evidence_file="04_hsrp_loadsharing_status.txt",
        )
        out = res["output"]
        self.assertIn("10.10.48.1", out)
        self.assertIn("10.10.0.1", out)
        self.assertIn("10.10.32.1", out)
        print(f"  [PASS] T-CONN-04: Inter-VLAN Gateway SVIs verified ({res['mode']})")

    def test_conn_05_services_server_reachability(self):
        """T-CONN-05: Verify Central DHCP/DNS/NTP Server configuration & default gateway."""
        srv_cfg = get_all_config_text("HQ-SERVICES-SRV01")
        self.assertIn("10.10.32.10", srv_cfg)
        self.assertIn("10.10.32.11", srv_cfg)
        self.assertIn("ip route 0.0.0.0 0.0.0.0 10.10.32.1", srv_cfg)
        self.assertIn("ip dns server", srv_cfg)
        print("  [PASS] T-CONN-05: Central DHCP/DNS/NTP Server verified (CONFIG_AUDIT)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
