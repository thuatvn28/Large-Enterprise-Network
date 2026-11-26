#!/usr/bin/env python3
"""
collect_evidence.py — Collect LIVE verification evidence from running GNS3 nodes.
Author: TVI Network Architecture & Engineering Team

Connects to GNS3 local console ports (127.0.0.1:5000-5032) to capture genuine
Cisco IOS CLI output into evidence/verification/. Never fabricates output.
"""

import getpass
import os
import socket
import sys
import time
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
EVIDENCE_VERIF_DIR = REPO_ROOT / "evidence" / "verification"
EVIDENCE_VERIF_DIR.mkdir(parents=True, exist_ok=True)

CAPTURE_PLAN = {
    "01_wan_ebgp_summary.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show ip bgp summary", "show ip route bgp"]),
        ("HANOI-EDGE-RTR01", 5018, ["show ip bgp summary", "show ip route bgp"]),
        ("DANANG-EDGE-RTR01", 5026, ["show ip bgp summary", "show ip route bgp"]),
    ],
    "02_ipsec_vti_fullmesh.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show crypto session detail", "ping 10.253.12.2", "ping 10.253.13.2"]),
        ("HANOI-EDGE-RTR01", 5018, ["show crypto session detail", "ping 10.253.23.2"]),
    ],
    "03_ospf_neighbors_internal.txt": [
        ("HCMC-DC-SPINE01", 5012, ["show ip ospf neighbor", "show ip route ospf"]),
        ("HCMC-EDGE-RTR01", 5004, ["show ip ospf neighbor"]),
        ("HCMC-DC-LEAF01", 5014, ["ping 10.10.32.1"]),
    ],
    "04_hsrp_loadsharing_status.txt": [
        ("HCMC-CORE-SW01", 5006, ["show standby brief"]),
        ("HANOI-CORE-SW01", 5020, ["show standby brief"]),
        ("DANANG-CORE-SW01", 5028, ["show standby brief"]),
    ],
    "05_layer2_lacp_portchannels.txt": [
        ("HCMC-CORE-SW01", 5006, ["show etherchannel summary", "show spanning-tree root"]),
        ("HANOI-CORE-SW01", 5020, ["show etherchannel summary"]),
        ("DANANG-CORE-SW01", 5028, ["show etherchannel summary"]),
        ("HANOI-ACC-SW01", 5024, ["show interfaces trunk"]),
    ],
    "06_phase4_nat_pat_statistics.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show ip nat statistics", "show ip nat translations"]),
        ("HANOI-EDGE-RTR01", 5018, ["show ip nat statistics", "show ip nat translations"]),
        ("DANANG-EDGE-RTR01", 5026, ["show ip nat statistics", "show ip nat translations"]),
    ],
    "07_phase4_qos_policy_maps.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show policy-map interface GigabitEthernet0/1"]),
        ("HANOI-EDGE-RTR01", 5018, ["show policy-map interface GigabitEthernet0/1"]),
        ("DANANG-EDGE-RTR01", 5026, ["show policy-map interface GigabitEthernet0/1"]),
    ],
}


def get_credentials():
    user = os.environ.get("TVI_NET_USER") or input("Enter CLI Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter CLI Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    return user, password, secret


def query_console(port, commands, creds, timeout=2.0):
    user, password, secret = creds
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect(("127.0.0.1", port))
    s.sendall(b"\r\n\r\n")
    time.sleep(0.4)

    banner = ""
    try:
        banner = s.recv(2048).decode("latin1", errors="ignore")
    except socket.timeout:
        pass

    if "Username:" in banner:
        s.sendall(f"{user}\r\n".encode("latin1"))
        time.sleep(0.3)
        s.sendall(f"{password}\r\n".encode("latin1"))
        time.sleep(0.4)
    elif ">" in banner:
        s.sendall(b"enable\r\n")
        time.sleep(0.3)
        s.sendall(f"{secret}\r\n".encode("latin1"))
        time.sleep(0.4)

    s.sendall(b"terminal length 0\r\n")
    time.sleep(0.3)
    try:
        s.recv(4096)
    except socket.timeout:
        pass

    outputs = []
    for cmd in commands:
        s.sendall(f"{cmd}\r\n".encode("latin1"))
        time.sleep(0.6)
        buf = ""
        while True:
            try:
                chunk = s.recv(4096).decode("latin1", errors="ignore")
                if not chunk:
                    break
                buf += chunk
                if "#" in chunk:
                    break
            except socket.timeout:
                break
        outputs.append(f"--- CMD: {cmd} ---\n{buf.strip()}\n")

    s.close()
    return "\n".join(outputs)


def main():
    print("=== TVI LIVE GNS3 EVIDENCE COLLECTOR ===")
    creds = get_credentials()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    captured = 0

    for filename, targets in CAPTURE_PLAN.items():
        sections = [
            "=" * 78,
            f"TVI LIVE GNS3 CAPTURE — {filename} | Captured: {timestamp}",
            "=" * 78,
            "",
        ]
        file_ok = False
        for hostname, port, cmds in targets:
            try:
                out = query_console(port, cmds, creds)
                sections.append(f"### [{hostname}] (127.0.0.1:{port})\n{out}\n")
                file_ok = True
                print(f"  [+] Captured {hostname} for {filename}")
            except Exception as e:
                print(f"  [-] Could not reach {hostname} (port {port}): {e}")

        if file_ok:
            (EVIDENCE_VERIF_DIR / filename).write_text("\n".join(sections), encoding="utf-8")
            captured += 1

    if captured == 0:
        print("\n[!] No live GNS3 console ports were reachable (127.0.0.1:5000-5032).")
        print("    Start TVI-Lab.gns3 in GNS3 first, then re-run this script.")
        sys.exit(1)

    print(f"\n[+] Successfully captured {captured}/{len(CAPTURE_PLAN)} live evidence files.")


if __name__ == "__main__":
    main()
