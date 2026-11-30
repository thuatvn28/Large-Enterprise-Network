#!/usr/bin/env python3
"""
test_qos.py — Quality of Service (QoS / MQC) Classification, Pre-Classify & LLQ Test Suite
"""

import sys
import unittest
from pathlib import Path

TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import get_all_config_text, query_device


class TestQualityOfService(unittest.TestCase):

    def test_qos_01_traffic_classification(self):
        """T-QOS-01: Verify MQC Class-Maps classify Voice (EF), Video (AF31) and Signaling (CS3)."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("class-map match-any CM-VOICE", cfg)
            self.assertIn("match dscp ef", cfg)
            self.assertIn("class-map match-any CM-VIDEO", cfg)
            self.assertIn("match dscp af31", cfg)
            self.assertIn("class-map match-any CM-SIGNAL", cfg)
            self.assertIn("match dscp cs3", cfg)
        print("  [PASS] T-QOS-01: MQC Traffic Classification Class-Maps verified")

    def test_qos_02_priority_queuing_llq(self):
        """T-QOS-02: Verify Policy-Map allocates Strict Priority (LLQ 20%) for Voice."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("policy-map PM-WAN-EDGE-QOS", cfg)
            self.assertIn("priority percent 20", cfg)
            self.assertIn("bandwidth percent 30", cfg)
        print("  [PASS] T-QOS-02: Low Latency Queuing (LLQ) Priority policy verified")

    def test_qos_03_wan_interface_and_ipsec_preclassify(self):
        """T-QOS-03: Verify service-policy on WAN interfaces & qos pre-classify on IPsec tunnels."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("service-policy output PM-WAN-EDGE-QOS", cfg)
            self.assertIn("qos pre-classify", cfg)
        print("  [PASS] T-QOS-03: WAN Egress Service-Policy & IPsec Pre-Classify verified")

    def test_qos_04_policy_map_inspection(self):
        """T-QOS-04: Verify QoS policy-map classes via live query or startup-config audit."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show policy-map interface GigabitEthernet0/1"],
            evidence_file="07_phase4_qos_policy_maps.txt",
        )
        out = res["output"]
        self.assertTrue("CM-VOICE" in out)
        self.assertTrue("CM-VIDEO" in out)
        self.assertTrue("class-default" in out)
        print(f"  [PASS] T-QOS-04: QoS Policy-Map Structure verified ({res['mode']})")


if __name__ == "__main__":
    unittest.main(verbosity=2)
