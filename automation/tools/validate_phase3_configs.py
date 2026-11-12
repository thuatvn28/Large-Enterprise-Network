#!/usr/bin/env python3
"""
Phase 3 Static Configuration Validator
Checks routing/WAN/overlay configs for correctness without a live lab.
"""
import os, re, sys, glob
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent.parent
CONFIG_DIRS = {
    "hq-hcmc-wan": REPO_ROOT / "configurations/hq-hcmc/wan",
    "hq-hcmc-core": REPO_ROOT / "configurations/hq-hcmc/core",
    "hq-hcmc-dist": REPO_ROOT / "configurations/hq-hcmc/distribution",
    "hanoi-wan": REPO_ROOT / "configurations/branch-hanoi/wan",
    "hanoi-sw": REPO_ROOT / "configurations/branch-hanoi/switches",
    "danang-wan": REPO_ROOT / "configurations/branch-danang/wan",
    "danang-sw": REPO_ROOT / "configurations/branch-danang/switches",
    "isp": REPO_ROOT / "configurations/isp",
}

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
    "10.253.12.0/30",
    "10.253.13.0/30",
    "10.253.23.0/30",
]

FORBIDDEN_PATTERNS = [
    # No plaintext passwords (PSK must be placeholder)
    (r'pre-shared-key\s+(?!<PSK_REPLACE_WITH_ENV_VAR>)\S+', "Plaintext PSK detected"),
    # No NAT commands in Phase 3
    (r'\bip nat\b', "NAT command found (not in Phase 3 scope)"),
    # No ACL policy (access-list 100+ or ip access-list extended)
    (r'ip access-list extended TVI-SECURE', "Phase 4 ACL policy found in Phase 3 file"),
    # No QoS policy-map
    (r'policy-map.*QOS', "QoS policy found (not in Phase 3 scope)"),
]

FORBIDDEN_REDISTRIBUTE = r'redistribute (connected|ospf|static).*into bgp'

def check_file_exists(checks, errors):
    for rel_path in EXPECTED_FILES:
        full_path = REPO_ROOT / rel_path
        if full_path.exists():
            checks.append(f"PASS | File exists: {rel_path}")
        else:
            errors.append(f"FAIL | Missing file: {rel_path}")

def check_router_ids(checks, errors):
    seen_rids = {}
    for fname, expected_rid in ROUTER_ID_MAP.items():
        # Find the file anywhere in config dirs
        found = list(REPO_ROOT.rglob(f"configurations/**/{fname}"))
        if not found:
            # Might not be created yet
            continue
        content = found[0].read_text(errors='ignore')
        if f"router-id {expected_rid}" in content:
            checks.append(f"PASS | router-id {expected_rid} in {fname}")
        else:
            errors.append(f"FAIL | Expected router-id {expected_rid} not found in {fname}")
        # Check for duplicate router-id
        if expected_rid in seen_rids:
            errors.append(f"FAIL | Duplicate router-id {expected_rid} in {fname} and {seen_rids[expected_rid]}")
        else:
            seen_rids[expected_rid] = fname

def check_tunnel_subnets_no_overlap(checks, errors):
    """Tunnel subnets must not overlap WAN or LAN blocks"""
    import ipaddress
    lan_blocks = [
        "10.10.0.0/16", "10.20.0.0/16", "10.30.0.0/16",
        "10.255.0.0/16", "10.254.0.0/16"
    ]
    tunnel_nets = [ipaddress.ip_network(t) for t in TUNNEL_SUBNETS]
    lan_nets = [ipaddress.ip_network(b) for b in lan_blocks]
    for tn in tunnel_nets:
        overlap = False
        for ln in lan_nets:
            if tn.overlaps(ln):
                errors.append(f"FAIL | Tunnel subnet {tn} overlaps LAN/WAN block {ln}")
                overlap = True
        if not overlap:
            checks.append(f"PASS | Tunnel subnet {tn} has no overlap with LAN/WAN blocks")

def check_passive_interface(checks, errors):
    """OSPF routers must have passive-interface default"""
    ospf_files = [
        "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01.cfg",
        "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01.cfg",
        "configurations/branch-danang/wan/DANANG-EDGE-RTR01.cfg",
        "configurations/hq-hcmc/core/HCMC-CORE-SW01-phase3-addon.cfg",
        "configurations/hq-hcmc/core/HCMC-CORE-SW02-phase3-addon.cfg",
    ]
    for rel in ospf_files:
        fp = REPO_ROOT / rel
        if not fp.exists():
            continue
        content = fp.read_text(errors='ignore')
        fname = fp.name
        if "passive-interface default" in content:
            checks.append(f"PASS | passive-interface default in {fname}")
        else:
            errors.append(f"FAIL | Missing passive-interface default in {fname}")

def check_bgp_asns(checks, errors):
    asn_map = {
        "HCMC-EDGE-RTR01.cfg": "65010",
        "HANOI-EDGE-RTR01.cfg": "65020",
        "DANANG-EDGE-RTR01.cfg": "65030",
    }
    for fname, expected_asn in asn_map.items():
        found = list(REPO_ROOT.rglob(f"configurations/**/{fname}"))
        if not found:
            continue
        content = found[0].read_text(errors='ignore')
        if f"router bgp {expected_asn}" in content:
            checks.append(f"PASS | router bgp {expected_asn} in {fname}")
        else:
            errors.append(f"FAIL | Expected 'router bgp {expected_asn}' not in {fname}")

def check_forbidden_patterns(checks, errors):
    all_phase3_configs = []
    wan_dirs = [
        "configurations/hq-hcmc/wan",
        "configurations/branch-hanoi/wan",
        "configurations/branch-danang/wan",
        "configurations/isp",
    ]
    addon_patterns = [
        "configurations/hq-hcmc/core/*-phase3-addon.cfg",
        "configurations/hq-hcmc/distribution/*.cfg",
        "configurations/branch-hanoi/switches/*-phase3-addon.cfg",
        "configurations/branch-danang/switches/*-phase3-addon.cfg",
    ]
    for d in wan_dirs:
        dp = REPO_ROOT / d
        if dp.exists():
            for f in dp.glob("*.cfg"):
                # Only check Phase 3 files, ignore Phase 4 add-on files
                if not f.name.endswith("-phase4-addon.cfg"):
                    all_phase3_configs.append(f)
    for pat in addon_patterns:
        all_phase3_configs.extend(list(REPO_ROOT.glob(pat)))
    
    for cfg_file in all_phase3_configs:
        content = cfg_file.read_text(errors='ignore')
        fname = cfg_file.name
        for pattern, msg in FORBIDDEN_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                errors.append(f"FAIL | {msg} in {fname}")
            # Only report PASS once per file for forbidden checks
        # Check redistribute into BGP
        if re.search(FORBIDDEN_REDISTRIBUTE, content, re.IGNORECASE):
            errors.append(f"FAIL | redistribute into BGP found in {fname} (use network statements only)")
    checks.append(f"PASS | Forbidden pattern scan complete on {len(all_phase3_configs)} files")

def check_prefix_lists(checks, errors):
    """Prefix-lists referenced in route-maps must be defined in same file"""
    wan_configs = [
        "configurations/hq-hcmc/wan/HCMC-EDGE-RTR01.cfg",
        "configurations/branch-hanoi/wan/HANOI-EDGE-RTR01.cfg",
        "configurations/branch-danang/wan/DANANG-EDGE-RTR01.cfg",
    ]
    for rel in wan_configs:
        fp = REPO_ROOT / rel
        if not fp.exists():
            continue
        content = fp.read_text(errors='ignore')
        fname = fp.name
        # Find all prefix-list references in route-maps
        refs = set(re.findall(r'match ip address prefix-list (\S+)', content))
        # Find all defined prefix-lists
        defined = set(re.findall(r'ip prefix-list (\S+)', content))
        for ref in refs:
            if ref in defined:
                checks.append(f"PASS | Prefix-list {ref} defined and referenced in {fname}")
            else:
                errors.append(f"FAIL | Prefix-list {ref} referenced but not defined in {fname}")

def main():
    checks = []
    errors = []
    
    print("=" * 60)
    print("TVI Phase 3 — Static Configuration Validator")
    print("=" * 60)
    
    check_file_exists(checks, errors)
    check_router_ids(checks, errors)
    check_tunnel_subnets_no_overlap(checks, errors)
    check_passive_interface(checks, errors)
    check_bgp_asns(checks, errors)
    check_forbidden_patterns(checks, errors)
    check_prefix_lists(checks, errors)
    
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
