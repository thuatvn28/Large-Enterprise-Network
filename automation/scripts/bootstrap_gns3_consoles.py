#!/usr/bin/env python3
"""
bootstrap_gns3_consoles.py — Zero-Touch GNS3 Console Configuration Loader
Pushes the 17 verified consolidated startup-configs onto running GNS3 QEMU nodes
via local console ports (127.0.0.1:5000-5032), substituting secret placeholders
from environment variables or getpass(), generating RSA-2048 SSH keys, and saving NVRAM.
"""

import argparse
import getpass
import os
import re
import socket
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONS_DIR = REPO_ROOT / "configurations" / "consolidated-startup-configs"

CONSOLE_TARGETS = [
    ("ISP-A-RTR01", 5000, "ISP_Startup_Configs/ISP-A-RTR01-startup-config.cfg"),
    ("ISP-B-RTR01", 5002, "ISP_Startup_Configs/ISP-B-RTR01-startup-config.cfg"),
    ("HCMC-EDGE-RTR01", 5004, "HQ_Startup_Configs/HCMC-EDGE-RTR01-startup-config.cfg"),
    ("HCMC-CORE-SW01", 5006, "HQ_Startup_Configs/HCMC-CORE-SW01-startup-config.cfg"),
    ("HCMC-CORE-SW02", 5008, "HQ_Startup_Configs/HCMC-CORE-SW02-startup-config.cfg"),
    ("HCMC-ACC-SW01", 5010, "HQ_Startup_Configs/HCMC-ACC-SW01-startup-config.cfg"),
    ("HCMC-DC-SPINE01", 5012, "HQ_Startup_Configs/HCMC-DC-SPINE01-startup-config.cfg"),
    ("HCMC-DC-LEAF01", 5014, "HQ_Startup_Configs/HCMC-DC-LEAF01-startup-config.cfg"),
    ("HQ-SERVICES-SRV01", 5016, "HQ_Startup_Configs/HQ-SERVICES-SRV01-startup-config.cfg"),
    ("HANOI-EDGE-RTR01", 5018, "Hanoi_Startup_Configs/HANOI-EDGE-RTR01-startup-config.cfg"),
    ("HANOI-CORE-SW01", 5020, "Hanoi_Startup_Configs/HANOI-CORE-SW01-startup-config.cfg"),
    ("HANOI-CORE-SW02", 5022, "Hanoi_Startup_Configs/HANOI-CORE-SW02-startup-config.cfg"),
    ("HANOI-ACC-SW01", 5024, "Hanoi_Startup_Configs/HANOI-ACC-SW01-startup-config.cfg"),
    ("DANANG-EDGE-RTR01", 5026, "DaNang_Startup_Configs/DANANG-EDGE-RTR01-startup-config.cfg"),
    ("DANANG-CORE-SW01", 5028, "DaNang_Startup_Configs/DANANG-CORE-SW01-startup-config.cfg"),
    ("DANANG-CORE-SW02", 5030, "DaNang_Startup_Configs/DANANG-CORE-SW02-startup-config.cfg"),
    ("DANANG-ACC-SW01", 5032, "DaNang_Startup_Configs/DANANG-ACC-SW01-startup-config.cfg"),
]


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


def drain(sock, wait=0.4):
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


def ensure_enable_prompt(sock, secret, max_wait=90):
    sock.sendall(b"\xff\xfd\x01\xff\xfd\x03\xff\xfd\x00\xff\xfb\x00\r\n")
    deadline = time.time() + max_wait
    buf = ""
    while time.time() < deadline:
        buf = (buf + drain(sock, 1.0))[-2500:]
        lines = [ln.strip() for ln in buf.splitlines() if ln.strip()]
        tail = lines[-1] if lines else ""
        if "initial configuration dialog" in buf.lower() or tail.endswith("[yes/no]:"):
            sock.sendall(b"no\r\n")
            buf = ""
            time.sleep(2.5)
            continue
        if "press return to get started" in buf.lower():
            sock.sendall(b"\r\n")
            buf = ""
            time.sleep(1.5)
            continue
        if "password:" in tail.lower():
            sock.sendall(f"{secret}\r\n".encode("latin1"))
            buf = ""
            time.sleep(1.0)
            continue
        if any(re.match(r"^[A-Za-z0-9_-]+#$", ln) for ln in lines[-3:]) or re.search(r"(?:^|\n)[A-Za-z0-9_-]+#", buf[-200:]):
            return
        if any(re.match(r"^[A-Za-z0-9_-]+>$", ln) for ln in lines[-3:]):
            sock.sendall(b"enable\r\n")
            buf = ""
            time.sleep(1.2)
            continue
        sock.sendall(b"\r\n")
        time.sleep(1.5)
    raise TimeoutError(f"Console did not reach EXEC '#' prompt within {max_wait}s (last: {buf[-120:]!r})")


def send_cmd_wait(sock, cmd, wait_prompt=True, timeout=8.0):
    sock.sendall((cmd + "\r\n").encode("latin1"))
    if not wait_prompt:
        time.sleep(0.15)
        return ""
    deadline = time.time() + timeout
    buf = ""
    while time.time() < deadline:
        buf += drain(sock, 0.12)
        if re.search(r"[A-Za-z0-9_()-]+#\s*$", buf) or "[yes/no]" in buf.lower() or "continue?" in buf.lower():
            return buf
    return buf


def push_to_console(hostname, port, cfg_lines, secret):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.6)
    try:
        s.connect(("127.0.0.1", port))
        ensure_enable_prompt(s, secret, max_wait=90)

        send_cmd_wait(s, "terminal length 0", timeout=5.0)
        send_cmd_wait(s, "configure terminal", timeout=5.0)

        has_ospfv2 = False
        has_ospfv3 = False
        syntax_warnings = []

        for ln in cfg_lines:
            stripped = ln.rstrip()
            if not stripped or stripped.lstrip().startswith("!"):
                continue
            low = stripped.strip().lower()
            if low == "end":
                continue
            if low.startswith("router ospf"):
                has_ospfv2 = True
            elif low.startswith("ipv6 router ospf"):
                has_ospfv3 = True
            resp = send_cmd_wait(s, stripped, wait_prompt=True, timeout=8.0)
            if "% invalid" in resp.lower() or "% incomplete" in resp.lower():
                syntax_warnings.append(stripped.strip())

        send_cmd_wait(s, "end", timeout=8.0)
        drain(s, 0.8)

        if syntax_warnings:
            print(f"  [!] {hostname}: {len(syntax_warnings)} command(s) reported CLI warning (first: {syntax_warnings[0]!r})")

        # Reset OSPF processes so configured Loopback0 router-id takes effect immediately
        if has_ospfv2:
            resp = send_cmd_wait(s, "clear ip ospf process", timeout=6.0)
            if "[no]" in resp.lower() or "reset all" in resp.lower():
                send_cmd_wait(s, "yes", timeout=8.0)
        if has_ospfv3:
            resp = send_cmd_wait(s, "clear ipv6 ospf process", timeout=6.0)
            if "[no]" in resp.lower() or "reset all" in resp.lower():
                send_cmd_wait(s, "yes", timeout=8.0)

        # Generate RSA 2048 keys for SSHv2 (answer yes if overwriting)
        send_cmd_wait(s, "configure terminal", timeout=5.0)
        resp = send_cmd_wait(s, "crypto key generate rsa general-keys modulus 2048", timeout=25.0)
        if "[yes/no]" in resp.lower() or "replace them" in resp.lower():
            send_cmd_wait(s, "yes", timeout=25.0)
        send_cmd_wait(s, "end", timeout=8.0)
        send_cmd_wait(s, "write memory", timeout=25.0)
    finally:
        s.close()


def main():
    parser = argparse.ArgumentParser(description="Bootstrap TVI GNS3 nodes via telnet consoles.")
    parser.add_argument("--only", default="", help="Comma-separated hostnames to provision (default: all 17).")
    args = parser.parse_args()
    only_set = {x.strip() for x in args.only.split(",") if x.strip()} if args.only else None

    print("=== TVI GNS3 ZERO-TOUCH CONSOLE BOOTSTRAPPER (17 NODES) ===")
    secret = os.environ.get("TVI_NET_SECRET") or os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter Lab Enable/Admin Secret to Provision: ")
    psk = os.environ.get("TVI_IPSEC_PSK") or getpass.getpass("Enter IPsec IKEv2 Pre-Shared Key to Provision: ")

    targets = [t for t in CONSOLE_TARGETS if (only_set is None or t[0] in only_set)]
    ok_count = 0
    for hostname, port, rel_cfg in targets:
        cfg_path = CONS_DIR / rel_cfg
        raw = cfg_path.read_text(encoding="utf-8")
        rendered = (
            raw.replace("<SECRET_REPLACE_WITH_ENV_VAR>", secret)
            .replace("<PSK_REPLACE_WITH_ENV_VAR>", psk)
            .splitlines()
        )
        try:
            print(f"[*] Provisioning {hostname} on 127.0.0.1:{port} ...")
            push_to_console(hostname, port, rendered, secret)
            print(f"  [+] {hostname} configured & saved to NVRAM.")
            ok_count += 1
        except Exception as e:
            print(f"  [-] Skipped {hostname} (port {port}): {e}")

    print(f"\n=== Completed: {ok_count}/{len(targets)} nodes bootstrapped ===")
    sys.exit(0 if ok_count == len(targets) else 1)


if __name__ == "__main__":
    main()
