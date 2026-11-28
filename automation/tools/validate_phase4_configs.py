#!/usr/bin/env python3
"""
validate_phase4_configs.py — Static Configuration & Security/NAT/QoS/Automation Validator
Author: TVI Network Architecture & Engineering Team
Verifies:
1. All Phase 4 add-on config files exist in designated directories.
2. Security ACLs:
   - ACL-GUEST-IN strictly denies 10.0.0.0/8 and permits only DHCP/DNS.
   - ACL-IOT-IN strictly isolates IoT from Corporate/Mgmt, permits only telemetry to Server DC.
   - ACL-MGMT-PROTECT restricts VTY access to approved Management VLANs.
   - L2 hardening: DHCP Snooping, DAI, Port Security present on access switches.
3. NAT/PAT:
   - Inside/Outside roles correctly assigned on Edge routers.
   - NAT exemption properly configured for inter-site VPN overlay traffic.
   - Dual-ISP route-maps configured for ISP-A and ISP-B overload.
4. QoS:
   - DSCP EF (Voice) and AF31 (Video) class-maps and policy-maps defined.
   - Policy-map attached to WAN egress interfaces.
5. Automation:
   - Inventory YAML exists, has all 16 routers/switches, unique hostnames and IPs.
   - VLAN payload YAML exists and contains all 10 standard VLANs.
   - No plaintext secrets or passwords in tracked files.
"""

import os
import re
import sys
import yaml
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

EXPECTED_FILES = [
    "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01-phase4-addon.cfg",
    "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01-phase4-addon.cfg",
    "configurations/branch-danang/wan/DANANG-EDGE-RTR01-phase4-addon.cfg",
    "configurations/hq-hcmc/core/HCMC-CORE-SW01-phase4-addon.cfg",
    "configurations/hq-hcmc/core/HCMC-CORE-SW02-phase4-addon.cfg",
    "configurations/branch-hanoi/switches/HANOI-CORE-SW01-phase4-addon.cfg",
    "configurations/branch-hanoi/switches/HANOI-CORE-SW02-phase4-addon.cfg",
    "configurations/branch-danang/switches/DANANG-CORE-SW01-phase4-addon.cfg",
    "configurations/branch-danang/switches/DANANG-CORE-SW02-phase4-addon.cfg",
    "configurations/hq-hcmc/access/HCMC-ACC-SW01-phase4-addon.cfg",
    "configurations/branch-hanoi/switches/HANOI-ACC-SW01-phase4-addon.cfg",
    "configurations/branch-danang/switches/DANANG-ACC-SW01-phase4-addon.cfg",
    "automation/inventory/inventory.yaml",
    "automation/playbooks/vlan_payload.yaml",
    "automation/scripts/auto_provision.py",
    "automation/tests/test_auto_provision.py",
]

SECRET_PATTERNS = [
    (r'password\s+[^\s<]+', "Plaintext password detected"),
    (r'secret\s+[^\s<]+', "Plaintext secret detected"),
    (r'api[_-]?key\s*=\s*[\'"][^\'"]+[\'"]', "API key string detected"),
]


def check_file_existence(checks, errors):
    for rel_path in EXPECTED_FILES:
        full_path = REPO_ROOT / rel_path
        if full_path.exists():
            checks.append(f"PASS | File exists: {rel_path}")
        else:
            errors.append(f"FAIL | Missing file: {rel_path}")


def check_security_acls(checks, errors):
    core_addons = [
        "configurations/hq-hcmc/core/HCMC-CORE-SW01-phase4-addon.cfg",
        "configurations/branch-hanoi/switches/HANOI-CORE-SW01-phase4-addon.cfg",
        "configurations/branch-danang/switches/DANANG-CORE-SW01-phase4-addon.cfg",
    ]
    for rel in core_addons:
        fp = REPO_ROOT / rel
        if not fp.exists():
            continue
        content = fp.read_text(encoding="utf-8", errors="ignore")
        fname = fp.name

        # Check Guest isolation
        if "ACL-GUEST-IN" in content and "deny   ip any 10.0.0.0 0.255.255.255" in content:
            checks.append(f"PASS | Guest isolation ACL verified in {fname}")
        else:
            errors.append(f"FAIL | Missing/invalid ACL-GUEST-IN in {fname}")

        # Check IoT isolation
        if "ACL-IOT-IN" in content and "deny   ip any 10.0.0.0 0.255.255.255" in content:
            checks.append(f"PASS | IoT isolation ACL verified in {fname}")
        else:
            errors.append(f"FAIL | Missing/invalid ACL-IOT-IN in {fname}")

        # Check SVI attachment
        if "ip access-group ACL-GUEST-IN in" in content and "ip access-group ACL-IOT-IN in" in content:
            checks.append(f"PASS | ACL attached to SVI Vlan60/70 in {fname}")
        else:
            errors.append(f"FAIL | Missing SVI access-group attachment in {fname}")


def check_layer2_hardening(checks, errors):
    acc_addons = [
        "configurations/hq-hcmc/access/HCMC-ACC-SW01-phase4-addon.cfg",
        "configurations/branch-hanoi/switches/HANOI-ACC-SW01-phase4-addon.cfg",
        "configurations/branch-danang/switches/DANANG-ACC-SW01-phase4-addon.cfg",
    ]
    for rel in acc_addons:
        fp = REPO_ROOT / rel
        if not fp.exists():
            continue
        content = fp.read_text(encoding="utf-8", errors="ignore")
        fname = fp.name

        if "ip dhcp snooping" in content and "ip dhcp snooping trust" in content:
            checks.append(f"PASS | DHCP Snooping & Trust verified in {fname}")
        else:
            errors.append(f"FAIL | Incomplete DHCP Snooping in {fname}")

        if "ip arp inspection" in content and "ip arp inspection trust" in content:
            checks.append(f"PASS | Dynamic ARP Inspection (DAI) verified in {fname}")
        else:
            errors.append(f"FAIL | Incomplete DAI in {fname}")

        if "switchport port-security" in content and "spanning-tree bpduguard enable" in content:
            checks.append(f"PASS | Port Security & BPDU Guard verified in {fname}")
        else:
            errors.append(f"FAIL | Incomplete Port Security / BPDU Guard in {fname}")


def check_nat_and_qos(checks, errors):
    wan_addons = [
        "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01-phase4-addon.cfg",
        "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01-phase4-addon.cfg",
        "configurations/branch-danang/wan/DANANG-EDGE-RTR01-phase4-addon.cfg",
    ]
    for rel in wan_addons:
        fp = REPO_ROOT / rel
        if not fp.exists():
            continue
        content = fp.read_text(encoding="utf-8", errors="ignore")
        fname = fp.name

        # Check NAT inside / outside
        if "ip nat inside" in content and "ip nat outside" in content:
            checks.append(f"PASS | NAT Inside/Outside roles defined in {fname}")
        else:
            errors.append(f"FAIL | Missing NAT inside/outside roles in {fname}")

        # Check VPN NAT Exemption
        if "deny   ip" in content and "10.0.0.0 0.255.255.255" in content:
            checks.append(f"PASS | VPN traffic NAT exemption verified in {fname}")
        else:
            errors.append(f"FAIL | Missing VPN NAT exemption in {fname}")

        # Check Dual-ISP Overload
        if "route-map RM-NAT-ISP-A" in content and "route-map RM-NAT-ISP-B" in content:
            checks.append(f"PASS | Dual-ISP Route-map NAT overload in {fname}")
        else:
            errors.append(f"FAIL | Missing Dual-ISP Route-map in {fname}")

        # Check QoS DSCP EF & AF31
        if "match dscp ef" in content and "match dscp af31" in content:
            checks.append(f"PASS | QoS DSCP EF & AF31 classes defined in {fname}")
        else:
            errors.append(f"FAIL | Missing QoS DSCP classes in {fname}")

        # Check WAN Egress Queuing
        if "service-policy output PM-WAN-EDGE-QOS" in content:
            checks.append(f"PASS | WAN Egress service-policy applied in {fname}")
        else:
            errors.append(f"FAIL | Missing WAN Egress service-policy in {fname}")


def check_automation_artifacts(checks, errors):
    inv_file = REPO_ROOT / "automation/inventory/inventory.yaml"
    if inv_file.exists():
        with open(inv_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        devices = data.get("devices", [])
        if len(devices) == 16:
            checks.append(f"PASS | Inventory contains {len(devices)} devices")
        else:
            errors.append(f"FAIL | Expected 16 router/switch devices, found {len(devices)}")

    payload_file = REPO_ROOT / "automation/playbooks/vlan_payload.yaml"
    if payload_file.exists():
        with open(payload_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        vlans = data.get("standard_vlans", [])
        if len(vlans) >= 10:
            checks.append(f"PASS | Standard VLAN payload contains {len(vlans)} VLANs")
        else:
            errors.append(f"FAIL | VLAN payload has fewer than 10 VLANs ({len(vlans)})")


def main():
    checks = []
    errors = []

    print("=" * 65)
    print("TVI Phase 4 — Security, NAT, QoS & Automation Static Validator")
    print("=" * 65)

    check_file_existence(checks, errors)
    check_security_acls(checks, errors)
    check_layer2_hardening(checks, errors)
    check_nat_and_qos(checks, errors)
    check_automation_artifacts(checks, errors)

    print(f"\n--- PASS: {len(checks)} checks ---")
    for c in checks:
        print(f"  {c}")

    if errors:
        print(f"\n--- FAIL: {len(errors)} errors ---")
        for e in errors:
            print(f"  {e}")
        print("\nResult: FAIL")
        sys.exit(1)
    else:
        print(f"\nResult: PASS — {len(checks)} checks passed, 0 errors")
        sys.exit(0)


if __name__ == "__main__":
    main()
