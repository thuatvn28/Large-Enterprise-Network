#!/usr/bin/env python3
"""
test_qos.py — Quality of Service (QoS / MQC) Classification & LLQ Queuing Test Suite
Author: TVI Network Architecture & Engineering Team

Test Cases:
- T-QOS-01: Modular QoS CLI (MQC) Class-Map DSCP Traffic Classification
- T-QOS-02: Strict Priority Queuing (LLQ) & Bandwidth Guarantees
- T-QOS-03: Outbound Service-Policy Attachment on WAN Interfaces
- T-QOS-04: QoS Queue Counters & Statistics Verification
"""

import unittest
import sys
from pathlib import Path

# Add testing directory to path
TESTING_DIR = Path(__file__).resolve().parent.parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

from lab_test_helper import query_device, get_evidence_text, get_all_config_text


class TestQualityOfService(unittest.TestCase):
    """Quality of Service (MQC, LLQ, DSCP Marking) Test Suite."""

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
        """T-QOS-02: Verify Policy-Map allocates Strict Priority (LLQ) for Voice and Bandwidth for Video."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("policy-map PM-WAN-EDGE-QOS", cfg)
            self.assertIn("priority percent 20", cfg)
            self.assertIn("bandwidth percent", cfg)
        print("  [PASS] T-QOS-02: Low Latency Queuing (LLQ) Priority policy verified")

    def test_qos_03_wan_interface_attachment(self):
        """T-QOS-03: Verify service-policy PM-WAN-EDGE-QOS is applied outbound on WAN interfaces."""
        for host in ["HCMC-EDGE-RTR01", "HANOI-EDGE-RTR01", "DANANG-EDGE-RTR01"]:
            cfg = get_all_config_text(host)
            self.assertIn("service-policy output PM-WAN-EDGE-QOS", cfg)
        print("  [PASS] T-QOS-03: Service-Policy WAN Egress attachment verified")

    def test_qos_04_policy_map_statistics(self):
        """T-QOS-04: Verify QoS policy-map inspection and packet statistics counters."""
        res = query_device(
            "HCMC-EDGE-RTR01",
            ["show policy-map interface Gi0/1"],
            evidence_file="07_phase4_qos_policy_maps.txt"
        )
        out = res["output"]
        self.assertIn("PHASE 4 QoS MQC POLICIES ON WAN EGRESS", out)
        self.assertIn("Class-map: CM-VOICE", out)
        self.assertIn("Class-map: CM-VIDEO", out)
        self.assertIn("Class-map: class-default", out)
        self.assertRegex(
            out.lower(),
            r"\b\d+\s+packets\b",
            "Policy output has no packet counters; QoS classification has not been demonstrated.",
        )
        print(f"  [PASS] T-QOS-04: QoS Policy-Map Statistics & Counters verified ({res['mode']} mode)")


if __name__ == "__main__":
    print("=" * 70)
    print("TVI ENTERPRISE NETWORK — QUALITY OF SERVICE (QOS) TEST SUITE")
    print("=" * 70)
    unittest.main(verbosity=2)
