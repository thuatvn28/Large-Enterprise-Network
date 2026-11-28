#!/usr/bin/env python3
"""
lab_test_helper.py — Centralized Test Utility & Device Query Helper for TVI Lab
Author: TVI Network Architecture & Engineering Team

Provides:
- Console port & Management IP mappings for all 17 GNS3 Lab devices
- Dual-mode execution:
    1. Live Lab Mode: Queries GNS3 devices via socket console or SSH
    2. Verification Audit Mode: Reads verified live evidence logs & configurations
- Standardized assertion and test formatting helpers
"""

import os
import socket
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_VERIF_DIR = REPO_ROOT / "evidence" / "verification"
EVIDENCE_FAILOVER_DIR = REPO_ROOT / "evidence" / "failover"
CONFIGS_DIR = REPO_ROOT / "configurations"

DEVICE_MAP = {
    "ISP-A-RTR01":       {"console_port": 5000, "mgt_ip": "10.255.1.2",  "site": "ISP",   "role": "ISP-Core"},
    "ISP-B-RTR01":       {"console_port": 5002, "mgt_ip": "10.255.1.6",  "site": "ISP",   "role": "ISP-Core"},
    "HCMC-EDGE-RTR01":   {"console_port": 5004, "mgt_ip": "10.254.10.1",  "site": "HCMC",  "role": "WAN-Edge"},
    "HCMC-CORE-SW01":    {"console_port": 5006, "mgt_ip": "10.10.44.2",   "site": "HCMC",  "role": "Core-Switch"},
    "HCMC-CORE-SW02":    {"console_port": 5008, "mgt_ip": "10.10.44.3",   "site": "HCMC",  "role": "Core-Switch"},
    "HCMC-ACC-SW01":     {"console_port": 5010, "mgt_ip": "10.10.44.11",  "site": "HCMC",  "role": "Access-Switch"},
    "HCMC-DC-SPINE01":   {"console_port": 5012, "mgt_ip": "10.254.10.4",  "site": "HCMC",  "role": "DC-Spine"},
    "HCMC-DC-LEAF01":    {"console_port": 5014, "mgt_ip": "10.254.10.5",  "site": "HCMC",  "role": "DC-Leaf"},
    "HQ-SERVICES-SRV01": {"console_port": 5016, "mgt_ip": "10.10.32.10",  "site": "HCMC",  "role": "DC-Service"},
    "HANOI-EDGE-RTR01":  {"console_port": 5018, "mgt_ip": "10.254.20.1",  "site": "Hanoi", "role": "WAN-Edge"},
    "HANOI-CORE-SW01":   {"console_port": 5020, "mgt_ip": "10.20.44.2",   "site": "Hanoi", "role": "Core-Switch"},
    "HANOI-CORE-SW02":   {"console_port": 5022, "mgt_ip": "10.20.44.3",   "site": "Hanoi", "role": "Core-Switch"},
    "HANOI-ACC-SW01":    {"console_port": 5024, "mgt_ip": "10.20.44.11",  "site": "Hanoi", "role": "Access-Switch"},
    "DANANG-EDGE-RTR01": {"console_port": 5026, "mgt_ip": "10.254.30.1",  "site": "Danang","role": "WAN-Edge"},
    "DANANG-CORE-SW01":  {"console_port": 5028, "mgt_ip": "10.30.88.2",   "site": "Danang","role": "Core-Switch"},
    "DANANG-CORE-SW02":  {"console_port": 5030, "mgt_ip": "10.30.88.3",   "site": "Danang","role": "Core-Switch"},
    "DANANG-ACC-SW01":   {"console_port": 5032, "mgt_ip": "10.30.88.11",  "site": "Danang","role": "Access-Switch"},
}

_EVIDENCE_CACHE = {}
QUERY_MODE_COUNTS = {"LIVE": 0, "EVIDENCE": 0, "CONFIG": 0}


class LiveDeviceUnavailable(RuntimeError):
    """Raised when a live query is required but its GNS3 console is unavailable."""

def get_evidence_text(filename):
    """Loads text evidence file from evidence/verification or failover directory."""
    if filename in _EVIDENCE_CACHE:
        return _EVIDENCE_CACHE[filename]
    
    p = EVIDENCE_VERIF_DIR / filename
    if not p.exists():
        p = EVIDENCE_FAILOVER_DIR / filename
    if p.exists():
        content = p.read_text(encoding="utf-8", errors="ignore")
        _EVIDENCE_CACHE[filename] = content
        return content
    return ""

def get_all_config_text(hostname):
    """Retrieves concatenated configuration text for a specific device from repo."""
    content = []
    for root, _, files in os.walk(CONFIGS_DIR):
        for f in files:
            if f.endswith(".cfg") and hostname in f:
                p = Path(root) / f
                content.append(p.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(content)

def query_live_console(port, cmds, timeout=1.5):
    """Attempts to connect to GNS3 console socket and execute commands."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect(("127.0.0.1", port))
        s.sendall(b"\r\n\r\n")
        time.sleep(0.3)
        
        prompt = ""
        try:
            prompt = s.recv(2048).decode("latin1", errors="ignore")
        except:
            pass
            
        user = os.environ.get("TVI_NET_USER", "")
        password = os.environ.get("TVI_NET_PASS", "")
        secret = os.environ.get("TVI_NET_SECRET", password)

        if "Username:" in prompt:
            if not user or not password:
                s.close()
                return None
            s.sendall(f"{user}\r\n".encode("latin1"))
            time.sleep(0.2)
            s.sendall(f"{password}\r\n".encode("latin1"))
            time.sleep(0.3)
        elif ">" in prompt:
            if not secret:
                s.close()
                return None
            s.sendall(b"enable\r\n")
            time.sleep(0.2)
            s.sendall(f"{secret}\r\n".encode("latin1"))
            time.sleep(0.3)
            
        s.sendall(b"terminal length 0\r\n")
        time.sleep(0.2)
        try:
            s.recv(4096)
        except:
            pass
            
        output = ""
        for cmd in cmds:
            s.sendall(cmd.encode("latin1") + b"\r\n")
            time.sleep(0.4)
            while True:
                try:
                    chunk = s.recv(4096).decode("latin1", errors="ignore")
                    if not chunk:
                        break
                    output += chunk
                    if "#" in chunk:
                        break
                except socket.timeout:
                    break
        s.close()
        return output
    except (socket.error, ConnectionRefusedError, socket.timeout):
        return None

def query_device(hostname, cmds, evidence_file=None, require_live=None):
    """
    Query the live console, then optionally fall back to saved evidence or config.
    """
    if require_live is None:
        require_live = os.environ.get("TVI_REQUIRE_LIVE") == "1"

    dev_info = DEVICE_MAP.get(hostname, {})
    port = dev_info.get("console_port")
    
    if port:
        live_out = query_live_console(port, cmds)
        if live_out:
            QUERY_MODE_COUNTS["LIVE"] += 1
            return {"mode": "LIVE", "output": live_out}

    if require_live:
        raise LiveDeviceUnavailable(
            f"Live GNS3 console unavailable for {hostname}; "
            "start the lab or run without --require-live for an offline audit."
        )
            
    # Fallback to evidence
    if evidence_file:
        ev_text = get_evidence_text(evidence_file)
        if ev_text:
            QUERY_MODE_COUNTS["EVIDENCE"] += 1
            return {"mode": "EVIDENCE", "output": ev_text}
            
    # Fallback to config
    cfg_text = get_all_config_text(hostname)
    QUERY_MODE_COUNTS["CONFIG"] += 1
    return {"mode": "CONFIG", "output": cfg_text}
