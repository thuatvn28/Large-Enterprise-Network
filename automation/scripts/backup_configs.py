#!/usr/bin/env python3
"""
backup_configs.py — Automated Network Device Configuration Backup Engine
Author: TVI Network Architecture & Engineering Team

Features:
- External YAML inventory loading (Single Source of Truth)
- Live SSH backup via Netmiko (with optional offline snapshot fallback for unit tests)
- Captures 'show running-config' and 'show ip interface brief'
- Automatic redaction of passwords, secrets, and PSKs (Zero Leakage)
- Logs events to both automation/logs/automation.log and automation/logs/backup.log
"""

import getpass
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path
import yaml

try:
    from netmiko import (
        ConnectHandler,
        NetmikoAuthenticationException,
        NetmikoTimeoutException,
    )
except ImportError:
    ConnectHandler = None

    class NetmikoTimeoutException(Exception):
        pass

    class NetmikoAuthenticationException(Exception):
        pass


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
INVENTORY_PATH = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
BACKUPS_DIR = REPO_ROOT / "automation" / "backups"
LOGS_DIR = REPO_ROOT / "automation" / "logs"
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("TVI-BackupEngine")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    for lf in (LOGS_DIR / "automation.log", LOGS_DIR / "backup.log"):
        fh = logging.FileHandler(lf, encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)


def mask_sensitive_data(config_text):
    """Redacts sensitive credentials, secrets, and keys from configuration text."""
    patterns = [
        (r"(password\s+(?:\d\s+)?)(\S+)", r"\1********"),
        (r"(secret\s+(?:\d\s+)?)(\S+)", r"\1********"),
        (r"(pre-shared-key\s+(?:hex\s+|local\s+|remote\s+)?)(\S+)", r"\1********"),
        (r"(key\s+string\s+)(\S+)", r"\1********"),
        (r"(snmp-server\s+community\s+)(\S+)", r"\1********"),
    ]
    masked = config_text
    for pattern, repl in patterns:
        masked = re.sub(pattern, repl, masked, flags=re.IGNORECASE)
    return masked


def load_inventory(path=INVENTORY_PATH):
    """Loads inventory YAML safely."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Inventory file not found: {path}")
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def backup_device(hostname, ip, port=22, device_type="cisco_ios", creds=None, allow_offline_fallback=True, output_dir=None):
    """
    Backs up a single device configuration via Netmiko SSH.
    When creds are not provided and environment variables are unset (e.g. offline unit test),
    can snapshot the consolidated repository startup-config if allow_offline_fallback=True.
    """
    target_dir = Path(output_dir) if output_dir else BACKUPS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger.info(f"--- Processing Backup for {hostname} ({ip}:{port}) ---")

    cfg_output = None
    int_output = None

    user = creds[0] if creds else os.environ.get("TVI_NET_USER")
    password = creds[1] if creds else os.environ.get("TVI_NET_PASS")
    secret = creds[2] if creds else (os.environ.get("TVI_NET_SECRET") or password)

    if ConnectHandler is not None and user and password:
        try:
            conn = ConnectHandler(
                device_type=device_type,
                host=ip,
                port=port,
                username=user,
                password=password,
                secret=secret,
                timeout=10,
            )
            conn.enable()
            cfg_output = conn.send_command("show running-config")
            int_output = conn.send_command("show ip interface brief")
            conn.disconnect()
        except (NetmikoTimeoutException, NetmikoAuthenticationException, Exception) as e:
            logger.error(f"[{hostname}] Live SSH backup failed on {ip}:{port}: {e}")
            if not allow_offline_fallback:
                return False

    if not cfg_output and allow_offline_fallback:
        consolidated = list((REPO_ROOT / "configurations" / "consolidated-startup-configs").rglob(f"{hostname}*.cfg"))
        config_files = consolidated or list((REPO_ROOT / "configurations").rglob(f"{hostname}*.cfg"))
        if config_files:
            combined = [f"! === OFFLINE REPO SNAPSHOT ({cf.name}) ===\n" + cf.read_text(encoding="utf-8", errors="ignore") for cf in config_files]
            cfg_output = "\n".join(combined)
            int_output = f"Offline repository snapshot for {hostname} (connect live lab for show ip interface brief)"
        else:
            logger.warning(f"[{hostname}] No configuration found to backup.")
            return False

    if not cfg_output:
        return False

    sanitized_cfg = mask_sensitive_data(cfg_output)
    cfg_file = target_dir / f"{hostname}_{timestamp}_backup.cfg"
    cfg_file.write_text(sanitized_cfg, encoding="utf-8")

    if int_output:
        int_file = target_dir / f"{hostname}_{timestamp}_interfaces.txt"
        int_file.write_text(int_output, encoding="utf-8")

    logger.info(f"[{hostname}] Backup saved successfully -> {cfg_file.name}")
    return True


def run_all_backups(live_only=False):
    """Runs backup across all devices in inventory."""
    data = load_inventory()
    devices = data.get("devices", [])
    logger.info(f"Loaded {len(devices)} devices from inventory. Starting backups...")

    user = os.environ.get("TVI_NET_USER") or input("Enter SSH Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter SSH Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    creds = (user, password, secret)

    success_count = 0
    for dev in devices:
        ok = backup_device(
            dev["hostname"],
            dev["ip"],
            port=dev.get("ssh_port", 22),
            device_type=dev.get("device_type", "cisco_ios"),
            creds=creds,
            allow_offline_fallback=not live_only,
        )
        if ok:
            success_count += 1

    logger.info(f"Backup job completed: {success_count}/{len(devices)} successful.")
    return success_count


if __name__ == "__main__":
    run_all_backups(live_only="--live-only" in sys.argv)
