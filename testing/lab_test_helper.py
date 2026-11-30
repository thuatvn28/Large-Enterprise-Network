#!/usr/bin/env python3
"""
lab_test_helper.py — Centralized Test Utility & Device Query Helper for TVI Lab
Supports two honest verification modes:
1. LIVE Lab Mode: Queries running GNS3 devices via local console socket (ports 5000-5032).
2. CONFIG_AUDIT Mode: Audits consolidated & modular startup-configs when GNS3 is offline
   (only reads evidence/verification/*.txt if genuine LIVE GNS3 captures exist).
"""

import os
import re
import socket
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_VERIF_DIR = REPO_ROOT / "evidence" / "verification"
EVIDENCE_FAILOVER_DIR = REPO_ROOT / "evidence" / "failover"
CONFIGS_DIR = REPO_ROOT / "configurations"
CONSOLIDATED_DIR = CONFIGS_DIR / "consolidated-startup-configs"

DEVICE_MAP = {
    "ISP-A-RTR01":       {"console_port": 5000, "mgt_ip": "10.255.1.2",  "site": "ISP",   "role": "ISP-Core"},
    "ISP-B-RTR01":       {"console_port": 5002, "mgt_ip": "10.255.1.6",  "site": "ISP",   "role": "ISP-Core"},
    "HCMC-EDGE-RTR01":   {"console_port": 5004, "mgt_ip": "10.254.10.1", "site": "HCMC",  "role": "WAN-Edge"},
    "HCMC-CORE-SW01":    {"console_port": 5006, "mgt_ip": "10.10.44.2",  "site": "HCMC",  "role": "Core-Switch"},
    "HCMC-CORE-SW02":    {"console_port": 5008, "mgt_ip": "10.10.44.3",  "site": "HCMC",  "role": "Core-Switch"},
    "HCMC-ACC-SW01":     {"console_port": 5010, "mgt_ip": "10.10.44.11", "site": "HCMC",  "role": "Access-Switch"},
    "HCMC-DC-SPINE01":   {"console_port": 5012, "mgt_ip": "10.254.10.4", "site": "HCMC",  "role": "DC-Spine"},
    "HCMC-DC-LEAF01":    {"console_port": 5014, "mgt_ip": "10.254.10.5", "site": "HCMC",  "role": "DC-Leaf"},
    "HQ-SERVICES-SRV01": {"console_port": 5016, "mgt_ip": "10.10.32.10", "site": "HCMC",  "role": "DC-Service"},
    "HANOI-EDGE-RTR01":  {"console_port": 5018, "mgt_ip": "10.254.20.1", "site": "Hanoi", "role": "WAN-Edge"},
    "HANOI-CORE-SW01":   {"console_port": 5020, "mgt_ip": "10.20.44.2",  "site": "Hanoi", "role": "Core-Switch"},
    "HANOI-CORE-SW02":   {"console_port": 5022, "mgt_ip": "10.20.44.3",  "site": "Hanoi", "role": "Core-Switch"},
    "HANOI-ACC-SW01":    {"console_port": 5024, "mgt_ip": "10.20.44.11", "site": "Hanoi", "role": "Access-Switch"},
    "DANANG-EDGE-RTR01": {"console_port": 5026, "mgt_ip": "10.254.30.1", "site": "Danang","role": "WAN-Edge"},
    "DANANG-CORE-SW01":  {"console_port": 5028, "mgt_ip": "10.30.88.2",  "site": "Danang","role": "Core-Switch"},
    "DANANG-CORE-SW02":  {"console_port": 5030, "mgt_ip": "10.30.88.3",  "site": "Danang","role": "Core-Switch"},
    "DANANG-ACC-SW01":   {"console_port": 5032, "mgt_ip": "10.30.88.11", "site": "Danang","role": "Access-Switch"},
}

_EVIDENCE_CACHE = {}


def get_evidence_text(filename):
    """Loads genuine live capture file if captured via collect_evidence.py."""
    if filename in _EVIDENCE_CACHE:
        return _EVIDENCE_CACHE[filename]
    for base in (EVIDENCE_VERIF_DIR, EVIDENCE_FAILOVER_DIR):
        p = base / filename
        if p.exists():
            content = p.read_text(encoding="utf-8", errors="ignore")
            if "TVI LIVE GNS3 CAPTURE" in content:
                _EVIDENCE_CACHE[filename] = content
                return content
    return ""


def get_all_config_text(hostname):
    """Retrieves consolidated startup-config (or concatenated modular configs) for a device."""
    cons = list(CONSOLIDATED_DIR.rglob(f"{hostname}*-startup-config.cfg"))
    if cons:
        return cons[0].read_text(encoding="utf-8", errors="ignore")
    content = []
    for root, _, files in os.walk(CONFIGS_DIR):
        if "consolidated-startup-configs" in root:
            continue
        for f in files:
            if f.endswith(".cfg") and hostname in f:
                content.append((Path(root) / f).read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(content)


def _strip_iac(b: bytes) -> str:
    out = bytearray()
    i = 0
    while i < len(b):
        if b[i] == 0xFF and i + 2 < len(b):
            i += 3
        else:
            out.append(b[i])
            i += 1
    return out.decode("latin1", errors="ignore")


def query_live_console(port, cmds, timeout=1.5):
    """Attempts to connect to GNS3 console socket and execute commands."""
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect(("127.0.0.1", port))
        s.sendall(b"\xff\xfd\x01\xff\xfd\x03\xff\xfd\x00\xff\xfb\x00\r\n")
        time.sleep(0.5)

        prompt = ""
        while True:
            try:
                c = s.recv(4096)
                if not c:
                    break
                prompt += _strip_iac(c)
            except socket.timeout:
                break

        user = os.environ.get("TVI_NET_USER", "")
        password = os.environ.get("TVI_NET_PASS", "")
        secret = os.environ.get("TVI_NET_SECRET", password)

        if "Username:" in prompt:
            if not user or not password:
                return None
            s.sendall(f"{user}\r\n".encode("latin1"))
            time.sleep(0.3)
            s.sendall(f"{password}\r\n".encode("latin1"))
            time.sleep(0.5)
        elif ">" in prompt and "#" not in prompt:
            if not secret:
                return None
            s.sendall(b"enable\r\n")
            time.sleep(0.3)
            s.sendall(f"{secret}\r\n".encode("latin1"))
            time.sleep(0.5)

        s.sendall(b"terminal length 0\r\n")
        time.sleep(0.4)
        while True:
            try:
                s.recv(4096)
            except socket.timeout:
                break

        output = ""
        for cmd in cmds:
            s.sendall(cmd.encode("latin1") + b"\r\n")
            max_wait = 18.0 if cmd.startswith("ping ") else 8.0
            deadline = time.time() + max_wait
            buf = ""
            time.sleep(0.8)
            while time.time() < deadline:
                try:
                    raw = s.recv(8192)
                    if not raw:
                        break
                    buf += _strip_iac(raw)
                    if re.search(r"[A-Za-z0-9_-]+#\s*$", buf.strip()):
                        break
                except socket.timeout:
                    if buf.strip():
                        break
            output += buf + "\n"
        return output
    except (socket.error, ConnectionRefusedError, socket.timeout):
        return None
    finally:
        if s is not None:
            try:
                s.close()
            except OSError:
                pass


def query_device(hostname, cmds, evidence_file=None):
    """
    Queries live GNS3 console if online; otherwise checks genuine captured evidence;
    otherwise returns CONFIG_AUDIT mode with the device's verified startup-config.
    """
    dev_info = DEVICE_MAP.get(hostname, {})
    port = dev_info.get("console_port")

    if port:
        live_out = query_live_console(port, cmds)
        if live_out:
            return {"mode": "LIVE", "output": live_out}

    if evidence_file:
        ev_text = get_evidence_text(evidence_file)
        if ev_text:
            return {"mode": "LIVE_CAPTURED_EVIDENCE", "output": ev_text}

    return {"mode": "CONFIG_AUDIT", "output": get_all_config_text(hostname)}
