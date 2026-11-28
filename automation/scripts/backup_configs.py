#!/usr/bin/env python3
"""
backup_configs.py — Automated Network Device Configuration Backup Engine
Author: TVI Network Architecture & Engineering Team

Features:
- External YAML inventory loading (Single Source of Truth)
- Timestamped configuration backups into automation/backups/
- Captures 'show running-config' and 'show ip interface brief'
- Automatic redaction of passwords, secrets and hashes (Zero Leakage)
- Explicit per-device failure handling when a live backup is unavailable
- Clean audit logging in automation/logs/backup.log
"""

import os
import sys
import yaml
import logging
import re
import getpass
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
INVENTORY_PATH = REPO_ROOT / "automation" / "inventory" / "inventory.yaml"
BACKUPS_DIR = REPO_ROOT / "automation" / "backups"
LOGS_DIR = REPO_ROOT / "automation" / "logs"
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "backup.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("TVI-BackupEngine")


def mask_sensitive_data(config_text):
    """Redacts sensitive credentials, secrets and keys from configuration text."""
    patterns = [
        (r"(password\s+(?:\d\s+)?)(\S+)", r"\1********"),
        (r"(secret\s+\d*\s*)(\S+)", r"\1********"),
        (r"(pre-shared-key\s+(?:hex|local\s+)?)(\S+)", r"\1********"),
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


def get_credentials():
    """Read SSH credentials from environment or prompt securely."""
    username = os.environ.get("TVI_NET_USER") or input("Enter SSH Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter SSH Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    return username, password, secret


def backup_device(
    hostname,
    ip,
    port=22,
    timeout=15,
    device_type="cisco_ios",
    creds=None,
    connector=None,
):
    """
    Back up a device over SSH; never substitute repository configs for live output.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger.info(f"--- Processing Backup for {hostname} ({ip}) ---")

    if creds is None:
        creds = get_credentials()
    username, password, secret = creds
    device_params = {
        "device_type": device_type,
        "host": ip,
        "username": username,
        "password": password,
        "secret": secret,
        "port": port,
        "timeout": timeout,
    }
    net_connect = None
    try:
        if connector is None:
            try:
                from netmiko import ConnectHandler
            except ImportError as exc:
                raise RuntimeError(
                    "netmiko is not installed. Run: pip install -r automation/requirements.txt"
                ) from exc
            connector = ConnectHandler

        net_connect = connector(**device_params)
        if hasattr(net_connect, "enable"):
            net_connect.enable()

        cfg_output = net_connect.send_command("show running-config")
        int_output = net_connect.send_command("show ip interface brief")
        if not cfg_output.strip() or not int_output.strip():
            raise RuntimeError(f"{hostname} returned empty backup command output.")

        cfg_file = BACKUPS_DIR / f"{hostname}_config_{timestamp}.cfg"
        int_file = BACKUPS_DIR / f"{hostname}_interfaces_{timestamp}.txt"
        cfg_file.write_text(mask_sensitive_data(cfg_output), encoding="utf-8")
        int_file.write_text(int_output, encoding="utf-8")
        logger.info(f"[{hostname}] Live backup saved successfully -> {cfg_file.name}")
        return True
    except Exception as exc:
        logger.error(f"[{hostname}] Live backup failed: {exc}")
        return False
    finally:
        if net_connect is not None and hasattr(net_connect, "disconnect"):
            net_connect.disconnect()


def run_all_backups():
    """Runs backup across all devices in inventory."""
    data = load_inventory()
    devices = data.get("devices", [])
    logger.info(f"Loaded {len(devices)} devices from inventory. Starting backups...")

    creds = get_credentials() if devices else None
    success_count = 0
    for dev in devices:
        h = dev["hostname"]
        ip = dev["ip"]
        if backup_device(
            h,
            ip,
            port=dev.get("ssh_port", 22),
            device_type=dev.get("device_type", "cisco_ios"),
            creds=creds,
        ):
            success_count += 1
            
    logger.info(f"Backup job completed: {success_count}/{len(devices)} successful.")
    return success_count


if __name__ == "__main__":
    total = len(load_inventory().get("devices", []))
    sys.exit(0 if run_all_backups() == total else 1)
