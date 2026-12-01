#!/usr/bin/env python3
"""
collect_evidence.py — Collect LIVE verification evidence from running GNS3 nodes.
Connects to GNS3 local console ports (127.0.0.1:5000-5032) to capture genuine
Cisco IOS CLI output into evidence/verification/ and evidence/failover/.
Never fabricates output.
"""

import getpass
import os
import re
import socket
import sys
import time
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
EVIDENCE_VERIF_DIR = REPO_ROOT / "evidence" / "verification"
EVIDENCE_FAILOVER_DIR = REPO_ROOT / "evidence" / "failover"
EVIDENCE_VERIF_DIR.mkdir(parents=True, exist_ok=True)
EVIDENCE_FAILOVER_DIR.mkdir(parents=True, exist_ok=True)

CAPTURE_PLAN = {
    "verification/01_wan_ebgp_summary.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show ip bgp summary", "show ip bgp 0.0.0.0", "show bgp ipv6 unicast summary", "show ip route bgp"]),
        ("HANOI-EDGE-RTR01", 5018, ["show ip bgp summary", "show ip bgp 0.0.0.0", "show ip route bgp"]),
        ("DANANG-EDGE-RTR01", 5026, ["show ip bgp summary", "show ip bgp 0.0.0.0", "show ip route bgp"]),
    ],
    "verification/02_ipsec_vti_fullmesh.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show crypto session detail", "ping 10.253.12.2", "ping 10.253.13.2", "ping 10.253.112.2", "ping 10.253.113.2"]),
        ("HANOI-EDGE-RTR01", 5018, ["show crypto session detail", "ping 10.253.23.2", "ping 10.253.123.2"]),
    ],
    "verification/03_ospf_neighbors_internal.txt": [
        ("HCMC-DC-SPINE01", 5012, ["show ip ospf neighbor", "show ipv6 ospf neighbor", "show ip route ospf"]),
        ("HCMC-EDGE-RTR01", 5004, ["show ip ospf neighbor", "show ipv6 ospf neighbor"]),
        ("HCMC-DC-LEAF01", 5014, ["ping 10.10.32.1", "ping 2001:db8:10:80::1"]),
    ],
    "verification/04_hsrp_loadsharing_status.txt": [
        ("HCMC-CORE-SW01", 5006, ["show standby brief", "show track 10"]),
        ("HANOI-CORE-SW01", 5020, ["show standby brief", "show track 10"]),
        ("DANANG-CORE-SW01", 5028, ["show standby brief", "show track 10"]),
    ],
    "verification/05_layer2_lacp_portchannels.txt": [
        ("HCMC-CORE-SW01", 5006, ["show etherchannel summary", "show spanning-tree root"]),
        ("HANOI-CORE-SW01", 5020, ["show etherchannel summary"]),
        ("DANANG-CORE-SW01", 5028, ["show etherchannel summary"]),
        ("HANOI-ACC-SW01", 5024, ["show interfaces trunk", "show ip dhcp snooping", "show ip arp inspection", "show port-security"]),
    ],
    "verification/06_phase4_nat_pat_statistics.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show ip nat statistics", "show ip nat translations"]),
        ("HQ-SERVICES-SRV01", 5016, ["show ip dhcp binding", "show ip dhcp pool", "show hosts"]),
        ("HCMC-CORE-SW01", 5006, ["show access-lists"]),
    ],
    "verification/07_phase4_qos_policy_maps.txt": [
        ("HCMC-EDGE-RTR01", 5004, [
            "ping 10.20.0.1 source Loopback0 tos 184 repeat 30",
            "ping 10.20.0.1 source Loopback0 tos 104 repeat 30",
            "ping 10.20.0.1 source Loopback0 tos 96 repeat 20",
            "show policy-map interface GigabitEthernet0/1",
        ]),
        ("HANOI-EDGE-RTR01", 5018, [
            "ping 10.10.0.1 source Loopback0 tos 184 repeat 30",
            "ping 10.10.0.1 source Loopback0 tos 104 repeat 30",
            "ping 10.10.0.1 source Loopback0 tos 96 repeat 20",
            "show policy-map interface GigabitEthernet0/1",
        ]),
        ("DANANG-EDGE-RTR01", 5026, [
            "ping 10.10.0.1 source Loopback0 tos 184 repeat 30",
            "ping 10.10.0.1 source Loopback0 tos 104 repeat 30",
            "ping 10.10.0.1 source Loopback0 tos 96 repeat 20",
            "show policy-map interface GigabitEthernet0/1",
        ]),
    ],
    "failover/08_wan_ipsla_eem_failover.txt": [
        ("HCMC-EDGE-RTR01", 5004, ["show ip route 0.0.0.0", "show ip sla summary", "show track 1", "show logging | include TVI-WAN-ALERT"]),
        ("HANOI-CORE-SW01", 5020, ["show standby brief", "show track 10"]),
        ("HANOI-CORE-SW02", 5022, ["show standby brief", "show track 10"]),
    ],
}


def get_credentials():
    user = os.environ.get("TVI_NET_USER") or input("Enter CLI Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter CLI Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    return user, password, secret


def strip_iac(b: bytes) -> str:
    out = bytearray()
    i = 0
    while i < len(b):
        if b[i] == 0xFF and i + 2 < len(b):
            i += 3
        else:
            out.append(b[i])
            i += 1
    return out.decode("latin1", errors="ignore")


def _drain(sock, wait=0.4):
    time.sleep(wait)
    raw = b""
    while True:
        try:
            chunk = sock.recv(8192)
            if not chunk:
                break
            raw += chunk
        except socket.timeout:
            break
    return strip_iac(raw)


def _ensure_enable_prompt(sock, user, password, secret, max_wait=20.0):
    """Reliably elevates console session to privileged EXEC '#' prompt."""
    sock.sendall(b"\xff\xfd\x01\xff\xfd\x03\xff\xfd\x00\xff\xfb\x00\r\n")
    deadline = time.time() + max_wait
    buf = ""
    while time.time() < deadline:
        buf = (buf + _drain(sock, 0.5))[-2000:]
        lines = [ln.strip() for ln in buf.splitlines() if ln.strip()]
        tail = lines[-1] if lines else ""
        if "username:" in tail.lower():
            sock.sendall(f"{user}\r\n".encode("latin1"))
            time.sleep(0.4)
            sock.sendall(f"{password}\r\n".encode("latin1"))
            buf = ""
            continue
        if "password:" in tail.lower():
            sock.sendall(f"{secret}\r\n".encode("latin1"))
            buf = ""
            continue
        if any(re.match(r"^[A-Za-z0-9_-]+#$", ln) for ln in lines[-3:]):
            return
        if any(re.match(r"^[A-Za-z0-9_-]+>$", ln) for ln in lines[-3:]):
            sock.sendall(b"enable\r\n")
            buf = ""
            continue
        sock.sendall(b"\r\n")


def query_console(port, commands, creds, timeout=1.5):
    user, password, secret = creds
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect(("127.0.0.1", port))
        _ensure_enable_prompt(s, user, password, secret)

        s.sendall(b"terminal length 0\r\n")
        _drain(s, 0.5)

        outputs = []
        for cmd in commands:
            s.sendall(f"{cmd}\r\n".encode("latin1"))
            max_wait = 20.0 if cmd.startswith("ping ") else 15.0
            deadline = time.time() + max_wait
            buf = ""
            idle_timeouts = 0
            time.sleep(0.6)
            while time.time() < deadline:
                try:
                    raw = s.recv(8192)
                    if not raw:
                        break
                    buf += strip_iac(raw)
                    idle_timeouts = 0
                    if re.search(r"(?:^|\n)[A-Za-z0-9_-]+#\s*$", buf.strip()):
                        break
                except socket.timeout:
                    idle_timeouts += 1
                    if buf.strip() and idle_timeouts >= 2:
                        break
            outputs.append(f"--- CMD: {cmd} ---\n{buf.strip()}\n")

        return "\n".join(outputs)
    finally:
        s.close()


def reset_placeholders():
    """Writes clean PENDING LIVE CAPTURE placeholders (zero fabricated CLI counters)."""
    for rel_file, targets in CAPTURE_PLAN.items():
        out_path = REPO_ROOT / "evidence" / rel_file
        out_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "=" * 78,
            f"STATUS: PENDING LIVE GNS3 CAPTURE — {out_path.name}",
            "Policy: Zero synthetic/fabricated CLI output permitted.",
            "How to populate: Boot TVI-Lab.gns3 -> run bootstrap_gns3_consoles.py -> run collect_evidence.py",
            "=" * 78,
            "",
            "Planned CLI verification commands:",
        ]
        for host, port, cmds in targets:
            lines.append(f"  * {host} (127.0.0.1:{port}): {', '.join(cmds)}")
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    if "--init-placeholders" in sys.argv:
        reset_placeholders()
        print("[OK] Reset all 8 evidence files to clean PENDING LIVE CAPTURE templates.")
        return

    print("=== TVI LIVE GNS3 EVIDENCE COLLECTOR ===")
    creds = get_credentials()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    captured = 0

    for rel_file, targets in CAPTURE_PLAN.items():
        out_path = REPO_ROOT / "evidence" / rel_file
        sections = [
            "=" * 78,
            f"TVI LIVE GNS3 CAPTURE — {out_path.name} | Captured: {timestamp}",
            "=" * 78,
            "",
        ]
        file_ok = False
        for hostname, port, cmds in targets:
            try:
                out = query_console(port, cmds, creds)
                sections.append(f"### [{hostname}] (127.0.0.1:{port})\n{out}\n")
                file_ok = True
                print(f"  [+] Captured {hostname} for {out_path.name}")
            except Exception as e:
                print(f"  [-] Could not reach {hostname} (port {port}): {e}")

        if file_ok:
            out_path.write_text("\n".join(sections), encoding="utf-8")
            captured += 1

    if captured == 0:
        print("\n[!] No live GNS3 console ports were reachable (127.0.0.1:5000-5032).")
        print("    Start TVI-Lab.gns3 in GNS3 first, then re-run this script.")
        sys.exit(1)

    print(f"\n[+] Successfully captured {captured}/{len(CAPTURE_PLAN)} live evidence files.")


if __name__ == "__main__":
    main()
