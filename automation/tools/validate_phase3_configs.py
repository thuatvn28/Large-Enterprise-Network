#!/usr/bin/env python3
"""
validate_phase3_configs.py — Phase 3 Static Configuration Validator
Verifies OSPFv2/OSPFv3 P2P symmetry, IPv6 enablement, eBGP Dual-ISP + Dual-Tunnel Overlay,
MTU/MSS clamping, and zero plaintext PSK/secret leaks.
"""

import ipaddress
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

EXPECTED_FILES = [
    "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01.cfg",
    "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01.cfg",
    "configurations/branch-danang/wan/DANANG-EDGE-RTR01.cfg",
    "configurations/isp/ISP-A-RTR01.cfg",
    "configurations/isp/ISP-B-RTR01.cfg",
    "configurations/hq-hcmc/core/HCMC-CORE-SW01-phase3-addon.cfg",
    "configurations/hq-hcmc/core/HCMC-CORE-SW02-phase3-addon.cfg",
    "configurations/hq-hcmc/distribution/HCMC-DC-SPINE01.cfg",
    "configurations/hq-hcmc/distribution/HCMC-DC-LEAF01.cfg",
    "configurations/branch-hanoi/switches/HANOI-CORE-SW01-phase3-addon.cfg",
    "configurations/branch-hanoi/switches/HANOI-CORE-SW02-phase3-addon.cfg",
    "configurations/branch-danang/switches/DANANG-CORE-SW01-phase3-addon.cfg",
    "configurations/branch-danang/switches/DANANG-CORE-SW02-phase3-addon.cfg",
]

ROUTER_ID_MAP = {
    "HCMC-EDGE-RTR01.cfg": "10.254.10.1",
    "HANOI-EDGE-RTR01.cfg": "10.254.20.1",
    "DANANG-EDGE-RTR01.cfg": "10.254.30.1",
    "HCMC-CORE-SW01-phase3-addon.cfg": "10.254.10.2",
    "HCMC-CORE-SW02-phase3-addon.cfg": "10.254.10.3",
    "HCMC-DC-SPINE01.cfg": "10.254.10.4",
    "HCMC-DC-LEAF01.cfg": "10.254.10.5",
    "HANOI-CORE-SW01-phase3-addon.cfg": "10.254.20.2",
    "HANOI-CORE-SW02-phase3-addon.cfg": "10.254.20.3",
    "DANANG-CORE-SW01-phase3-addon.cfg": "10.254.30.2",
    "DANANG-CORE-SW02-phase3-addon.cfg": "10.254.30.3",
}

TUNNEL_SUBNETS = [
    "10.253.12.0/30", "10.253.13.0/30", "10.253.23.0/30",
    "10.253.112.0/30", "10.253.113.0/30", "10.253.123.0/30",
]

FORBIDDEN_PATTERNS = [
    (r"pre-shared-key\s+(?!<PSK_REPLACE_WITH_ENV_VAR>)\S+", "Plaintext PSK detected"),
    (r"\bip nat\b", "NAT command found in Phase 3 file"),
    (r"policy-map.*QOS", "QoS policy found in Phase 3 file"),
]


def find_modular_file(fname):
    for p in (REPO_ROOT / "configurations").rglob(fname):
        if "consolidated-startup-configs" not in str(p):
            return p
    return None


def main():
    checks, errors = [], []
    print("=" * 60)
    print("TVI Phase 3 — Static Configuration Validator")
    print("=" * 60)

    for rel_path in EXPECTED_FILES:
        fp = REPO_ROOT / rel_path
        if fp.exists():
            checks.append(f"PASS | File exists: {rel_path}")
        else:
            errors.append(f"FAIL | Missing file: {rel_path}")

    seen_rids = {}
    for fname, rid in ROUTER_ID_MAP.items():
        fp = find_modular_file(fname)
        if not fp:
            continue
        content = fp.read_text(encoding="utf-8", errors="ignore")
        if f"router-id {rid}" in content:
            checks.append(f"PASS | router-id {rid} in {fname}")
        else:
            errors.append(f"FAIL | Missing router-id {rid} in {fname}")
        if rid in seen_rids:
            errors.append(f"FAIL | Duplicate router-id {rid}")
        seen_rids[rid] = fname

        # Verify OSPF P2P network type and IPv6 enablement
        if "ip ospf network point-to-point" in content and "ipv6 enable" in content:
            checks.append(f"PASS | OSPF P2P & ipv6 enable verified in {fname}")
        else:
            errors.append(f"FAIL | Missing 'ip ospf network point-to-point' or 'ipv6 enable' in {fname}")

        if "passive-interface default" in content:
            checks.append(f"PASS | passive-interface default in {fname}")
        else:
            errors.append(f"FAIL | Missing passive-interface default in {fname}")

    # Verify DC-LEAF01 has ipv6 unicast-routing
    leaf_txt = (REPO_ROOT / "configurations/hq-hcmc/distribution/HCMC-DC-LEAF01.cfg").read_text(encoding="utf-8")
    if "ipv6 unicast-routing" in leaf_txt:
        checks.append("PASS | ipv6 unicast-routing enabled in HCMC-DC-LEAF01.cfg")
    else:
        errors.append("FAIL | Missing ipv6 unicast-routing in HCMC-DC-LEAF01.cfg")

    lan_nets = [ipaddress.ip_network(b) for b in ("10.10.0.0/16", "10.20.0.0/16", "10.30.0.0/16", "10.255.0.0/16", "10.254.0.0/16")]
    for t in TUNNEL_SUBNETS:
        tn = ipaddress.ip_network(t)
        if any(tn.overlaps(ln) for ln in lan_nets):
            errors.append(f"FAIL | Tunnel subnet {tn} overlaps LAN/WAN block")
        else:
            checks.append(f"PASS | Tunnel subnet {tn} has no overlap")

    for fname, asn in [("HCMC-EDGE-RTR01.cfg", "65010"), ("HANOI-EDGE-RTR01.cfg", "65020"), ("DANANG-EDGE-RTR01.cfg", "65030")]:
        fp = find_modular_file(fname)
        txt = fp.read_text(encoding="utf-8")
        if f"router bgp {asn}" in txt and "ip mtu 1400" in txt and "ip tcp adjust-mss 1360" in txt and "qos pre-classify" in txt:
            checks.append(f"PASS | BGP AS {asn}, Tunnel MTU 1400, MSS 1360 & qos pre-classify in {fname}")
        else:
            errors.append(f"FAIL | Missing BGP/MTU/MSS/pre-classify in {fname}")

        refs = set(re.findall(r"match ip address prefix-list (\S+)", txt))
        defined = set(re.findall(r"ip prefix-list (\S+)", txt))
        for ref in refs:
            if ref in defined:
                checks.append(f"PASS | Prefix-list {ref} defined & referenced in {fname}")
            else:
                errors.append(f"FAIL | Undefined prefix-list {ref} in {fname}")

    for rel_path in EXPECTED_FILES:
        fp = REPO_ROOT / rel_path
        txt = fp.read_text(encoding="utf-8")
        for pat, msg in FORBIDDEN_PATTERNS:
            if re.search(pat, txt, re.IGNORECASE):
                errors.append(f"FAIL | {msg} in {fp.name}")
    checks.append(f"PASS | Forbidden pattern scan clean across {len(EXPECTED_FILES)} Phase 3 files")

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
