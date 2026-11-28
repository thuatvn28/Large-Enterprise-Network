#!/usr/bin/env python3
"""
run_all_lab_tests.py — Master Test Orchestrator & Execution Framework for TVI Lab
Author: TVI Network Architecture & Engineering Team

Orchestrates and executes all 6 Lab Test Suites:
1. Connectivity & Reachability (testing/connectivity)
2. Routing Protocols: OSPF & BGP (testing/routing)
3. Redundancy, HA & Failover (testing/redundancy)
4. Network Security & Hardening (testing/security)
5. Quality of Service (testing/qos)
6. Infrastructure Automation & Backup (testing/automation)
"""

import sys
import os
import time
import unittest
import argparse
from pathlib import Path

# Add current testing directory to path
TESTING_DIR = Path(__file__).resolve().parent
if str(TESTING_DIR) not in sys.path:
    sys.path.insert(0, str(TESTING_DIR))

# Import individual test classes
from connectivity.test_connectivity import TestNetworkConnectivity
from routing.test_routing import TestRoutingProtocols
from redundancy.test_redundancy import TestRedundancyAndHA
from security.test_security import TestNetworkSecurity
from qos.test_qos import TestQualityOfService
from automation.test_automation import TestNetworkAutomation


def run_all_suites(require_live=False):
    if require_live:
        os.environ["TVI_REQUIRE_LIVE"] = "1"

    start_time = time.time()
    
    suites = [
        ("Connectivity & P2P Reachability", TestNetworkConnectivity),
        ("Routing Protocols (OSPFv2, eBGP, Overlay)", TestRoutingProtocols),
        ("Redundancy, LACP, HSRP & Failover", TestRedundancyAndHA),
        ("Network Security, Hardening & ACLs", TestNetworkSecurity),
        ("Quality of Service (MQC & LLQ)", TestQualityOfService),
        ("Network Automation, Backup & Idempotency", TestNetworkAutomation),
    ]

    total_tests = 0
    total_passed = 0
    total_failed = 0
    results_matrix = []

    print("=" * 80)
    print(" TECHVIET INNOVATIONS (TVI) — NETWORK CHECK SUITES ")
    print(
        " Mode: LIVE DEVICE QUERIES REQUIRED"
        if require_live
        else " Mode: OFFLINE AUDIT (saved evidence/config may be used)"
    )
    print("=" * 80)
    print()

    for category_name, test_class in suites:
        print(f"\n>>> Running Test Suite: [{category_name}]")
        print("-" * 80)
        
        suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
        runner = unittest.TextTestRunner(verbosity=1)
        result = runner.run(suite)
        
        suite_tests = result.testsRun
        suite_failed = len(result.failures) + len(result.errors)
        suite_passed = suite_tests - suite_failed
        
        total_tests += suite_tests
        total_passed += suite_passed
        total_failed += suite_failed
        
        status_str = "PASS" if suite_failed == 0 else "FAIL"
        results_matrix.append((category_name, suite_tests, suite_passed, suite_failed, status_str))

    elapsed = time.time() - start_time

    print("\n" + "=" * 80)
    print("                     CHECK SUITE SUMMARY MATRIX                                ")
    print("=" * 80)
    print(f"{'Category / Test Suite':<45} | {'Tests':<6} | {'Pass':<6} | {'Fail':<6} | {'Status'}")
    print("-" * 80)
    for cat, t_count, p_count, f_count, status in results_matrix:
        print(f"{cat:<45} | {t_count:<6} | {p_count:<6} | {f_count:<6} | {status}")
    print("-" * 80)
    print(f"{'TOTAL CHECKS':<45} | {total_tests:<6} | {total_passed:<6} | {total_failed:<6} | {'PASS' if total_failed == 0 else 'FAIL'}")
    print("=" * 80)
    print(f"Execution Time: {elapsed:.2f} seconds")
    if total_failed:
        print("Overall Result: CHECKS FAILED — review stale evidence and failures above")
    elif require_live:
        print("Overall Result: PASSED — live device queries ran; static checks are included")
    else:
        print("Overall Result: OFFLINE AUDIT PASSED — this does not verify live lab behavior")
    print("=" * 80)
    print()

    return 0 if total_failed == 0 else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run TVI network checks.")
    parser.add_argument(
        "--require-live",
        action="store_true",
        help="Fail device-query checks instead of falling back to saved evidence/config.",
    )
    args = parser.parse_args()
    sys.exit(run_all_suites(require_live=args.require_live))
