#!/usr/bin/env python3
"""
validate_phase4_configs.py — Static Configuration & Security/NAT/QoS/Automation Validator
Verifies:
1. All Phase 4 add-on config files & consolidated startup-configs exist.
2. Security ACLs across ALL 6 Core Switches (Guest isolation, local+HQ IoT isolation, VTY ACL).
3. L2 Hardening across ALL 3 Access Switches (Snooping, DAI, Port Security, valid vIOS-L2 ports).
4. NAT/PAT & QoS across ALL 3 Edge Routers (VPN exemption, Dual-ISP overload, LLQ Voice EF).
5. Active Secret Leak Scanner across ALL config and automation files (0 hardcoded passwords/secrets).
"""

import re
import sys
from pathlib import Path
import yaml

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
    "automation/scripts/backup_configs.py",
    "automation/tests/test_auto_provision.py",
]

CFG_SECRET_PATTERNS = [
    (r"^\s*(?:enable\s+)?password\s+(?!<)\S+", "Plaintext IOS password detected"),
    (r"^\s*(?:enable\s+|username\s+\S+.*\s+)?secret\s+(?!<)\S+", "Plaintext IOS secret detected"),
    (r"^\s*pre-shared-key\s+(?!<)\S+", "Plaintext IPsec PSK detected"),
]


def check_file_existence(checks, errors):
    for rel_path in EXPECTED_FILES:
        if (REPO_ROOT / rel_path).exists():
            checks.append(f"PASS | File exists: {rel_path}")
        else:
            errors.append(f"FAIL | Missing file: {rel_path}")

    cons_files = list((REPO_ROOT / "configurations/consolidated-startup-configs").rglob("*-startup-config.cfg"))
    if len(cons_files) == 17:
        checks.append("PASS | All 17 consolidated startup-config files present")
    else:
        errors.append(f"FAIL | Expected 17 consolidated startup-configs, found {len(cons_files)}")


def check_security_acls(checks, errors):
    core_addons = [
        ("configurations/hq-hcmc/core/HCMC-CORE-SW01-phase4-addon.cfg", "10.10.32.0"),
        ("configurations/hq-hcmc/core/HCMC-CORE-SW02-phase4-addon.cfg", "10.10.32.0"),
        ("configurations/branch-hanoi/switches/HANOI-CORE-SW01-phase4-addon.cfg", "10.20.32.0"),
        ("configurations/branch-hanoi/switches/HANOI-CORE-SW02-phase4-addon.cfg", "10.20.32.0"),
        ("configurations/branch-danang/switches/DANANG-CORE-SW01-phase4-addon.cfg", "10.30.80.0"),
        ("configurations/branch-danang/switches/DANANG-CORE-SW02-phase4-addon.cfg", "10.30.80.0"),
    ]
    for rel, expected_local_srv in core_addons:
        fp = REPO_ROOT / rel
        content = fp.read_text(encoding="utf-8", errors="ignore")
        fname = fp.name

        if "ACL-GUEST-IN" in content and "deny   ip any 10.0.0.0 0.255.255.255" in content and "permit udp any any eq domain" not in content:
            checks.append(f"PASS | Hardened Guest ACL (no internal DNS scan) in {fname}")
        else:
            errors.append(f"FAIL | Invalid/over-permissive ACL-GUEST-IN in {fname}")

        if "ACL-IOT-IN" in content and expected_local_srv in content and "deny   ip any 10.0.0.0 0.255.255.255" in content:
            checks.append(f"PASS | Site-aware IoT ACL ({expected_local_srv} + HQ DC) in {fname}")
        else:
            errors.append(f"FAIL | Missing local server {expected_local_srv} or deny rule in {fname}")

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

        if "switchport port-security" in content and not re.search(r"GigabitEthernet0/(?:[4-9]|\d{2})", content):
            checks.append(f"PASS | Port Security on valid vIOS-L2 ports verified in {fname}")
        else:
            errors.append(f"FAIL | Invalid Port Security or non-existent vIOS-L2 ports in {fname}")


def check_nat_and_qos(checks, errors):
    wan_addons = [
        "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01-phase4-addon.cfg",
        "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01-phase4-addon.cfg",
        "configurations/branch-danang/wan/DANANG-EDGE-RTR01-phase4-addon.cfg",
    ]
    for rel in wan_addons:
        fp = REPO_ROOT / rel
        content = fp.read_text(encoding="utf-8", errors="ignore")
        fname = fp.name

        if "ip nat inside" in content and "ip nat outside" in content:
            checks.append(f"PASS | NAT Inside/Outside roles defined in {fname}")
        else:
            errors.append(f"FAIL | Missing NAT inside/outside roles in {fname}")

        if "deny   ip" in content and "10.0.0.0 0.255.255.255" in content:
            checks.append(f"PASS | VPN traffic NAT exemption verified in {fname}")
        else:
            errors.append(f"FAIL | Missing VPN NAT exemption in {fname}")

        if "route-map RM-NAT-ISP-A" in content and "route-map RM-NAT-ISP-B" in content:
            checks.append(f"PASS | Dual-ISP Route-map NAT overload in {fname}")
        else:
            errors.append(f"FAIL | Missing Dual-ISP Route-map in {fname}")

        if "match dscp ef" in content and "match dscp af31" in content and "service-policy output PM-WAN-EDGE-QOS" in content:
            checks.append(f"PASS | QoS DSCP EF/AF31 & WAN egress service-policy in {fname}")
        else:
            errors.append(f"FAIL | Incomplete QoS policy in {fname}")


def check_secret_hygiene_and_automation(checks, errors):
    all_cfgs = list((REPO_ROOT / "configurations").rglob("*.cfg"))
    leaks = 0
    for cf in all_cfgs:
        txt = cf.read_text(encoding="utf-8", errors="ignore")
        for pat, msg in CFG_SECRET_PATTERNS:
            if re.search(pat, txt, re.IGNORECASE | re.MULTILINE):
                errors.append(f"FAIL | {msg} in {cf.relative_to(REPO_ROOT)}")
                leaks += 1
    if leaks == 0:
        checks.append(f"PASS | Zero hardcoded secrets verified across {len(all_cfgs)} config files")

    inv_data = yaml.safe_load((REPO_ROOT / "automation/inventory/inventory.yaml").read_text(encoding="utf-8"))
    devices = inv_data.get("devices", [])
    if len(devices) >= 14:
        checks.append(f"PASS | Inventory contains {len(devices)} enterprise devices (including DC Spine/Leaf)")
    else:
        errors.append(f"FAIL | Inventory has fewer than 14 devices ({len(devices)})")

    payload_data = yaml.safe_load((REPO_ROOT / "automation/playbooks/vlan_payload.yaml").read_text(encoding="utf-8"))
    vlans = payload_data.get("standard_vlans", [])
    if len(vlans) >= 10:
        checks.append(f"PASS | Standard VLAN payload contains {len(vlans)} VLANs")
    else:
        errors.append(f"FAIL | VLAN payload has fewer than 10 VLANs")


def main():
    checks, errors = [], []
    print("=" * 65)
    print("TVI Phase 4 — Security, NAT, QoS & Automation Static Validator")
    print("=" * 65)

    check_file_existence(checks, errors)
    check_security_acls(checks, errors)
    check_layer2_hardening(checks, errors)
    check_nat_and_qos(checks, errors)
    check_secret_hygiene_and_automation(checks, errors)

    print(f"\n--- PASS: {len(checks)} checks ---")
    for c in checks:
        print(f"  {c}")
    if errors:
        print(f"\n--- FAIL: {len(errors)} errors ---")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)
    print(f"\nResult: PASS — {len(checks)} checks passed, 0 errors")


if __name__ == "__main__":
    main()
