#!/usr/bin/env python3
"""
auto_provision.py — TVI Enterprise Network Automation Provisioning Engine
Author: TVI Network Architecture & Engineering Team
Features:
- External YAML inventory & payload loading
- Zero hardcoded credentials (Env variables / secure getpass fallback)
- Timestamped Pre-change & Post-change backups (running-config & ip int brief)
- Baseline configuration & dynamic VLAN provisioning
- Idempotency & Per-device fault tolerance (continues on failure)
- Dry-run mode for safe execution planning
"""

import os
import sys
import yaml
import logging
import argparse
import getpass
from datetime import datetime
from pathlib import Path

# Setup logging
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LOGS_DIR = REPO_ROOT / "automation" / "logs"
BACKUPS_DIR = REPO_ROOT / "automation" / "backups"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)

log_file = LOGS_DIR / "automation.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("TVI-AutoProvision")

try:
    from netmiko import (
        ConnectHandler,
        NetmikoTimeoutException,
        NetmikoAuthenticationException,
    )
except ImportError:
    ConnectHandler = None

    class NetmikoTimeoutException(Exception):
        pass

    class NetmikoAuthenticationException(Exception):
        pass


def load_yaml(file_path):
    """Loads and validates a YAML file."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_credentials():
    """Retrieves credentials securely from environment or interactive prompt."""
    username = os.environ.get("TVI_NET_USER")
    password = os.environ.get("TVI_NET_PASS")
    secret = os.environ.get("TVI_NET_SECRET")

    if not username:
        logger.info("TVI_NET_USER not found in environment. Requesting input...")
        username = input("Enter SSH Username: ").strip()

    if not password:
        logger.info("TVI_NET_PASS not found in environment. Requesting input...")
        password = getpass.getpass("Enter SSH Password: ")

    if not secret:
        # Secret can default to password if omitted
        secret = password

    return username, password, secret


def generate_baseline_commands(payload):
    """Generates commands for baseline settings (AAA, NTP, Syslog, Banner, VTY)."""
    cmds = [
        "aaa new-model",
        "aaa authentication login default local",
    ]
    baseline = payload.get("baseline_settings", {})
    if "ntp_server" in baseline:
        cmds.append(f"ntp server {baseline['ntp_server']}")
    if "syslog_server" in baseline:
        cmds.append(f"logging host {baseline['syslog_server']}")
    if "banner" in baseline:
        banner_line = " ".join(
            line.strip() for line in str(baseline["banner"]).splitlines() if line.strip()
        )
        cmds.append(f"banner motd ^C {banner_line} ^C")
    if "exec_timeout_minutes" in baseline:
        t = baseline["exec_timeout_minutes"]
        cmds.extend([
            "line vty 0 4",
            f" exec-timeout {t} 0",
            "line vty 5 15",
            f" exec-timeout {t} 0"
        ])
    return cmds


def generate_vlan_commands(payload):
    """Generates idempotent VLAN configuration commands."""
    cmds = []
    for vlan in payload.get("standard_vlans", []):
        vid = vlan["id"]
        vname = vlan["name"]
        cmds.append(f"vlan {vid}")
        cmds.append(f" name {vname}")
    return cmds


def build_device_commands(device, payload):
    """Builds role-aware command set (VLANs only pushed to L2/L3 switches)."""
    cmds = list(generate_baseline_commands(payload))
    role = str(device.get("role", "")).lower()
    if "switch" in role or not role:
        cmds.extend(generate_vlan_commands(payload))
    return cmds


def save_backup(hostname, phase_tag, running_cfg, int_brief):
    """Saves timestamped backup files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    cfg_file = BACKUPS_DIR / f"{hostname}_{phase_tag}_config_{timestamp}.cfg"
    int_file = BACKUPS_DIR / f"{hostname}_{phase_tag}_interfaces_{timestamp}.txt"

    with open(cfg_file, "w", encoding="utf-8") as f:
        f.write(running_cfg)
    with open(int_file, "w", encoding="utf-8") as f:
        f.write(int_brief)

    logger.info(f"[{hostname}] Backup saved: {cfg_file.name}")
    return cfg_file, int_file


def process_device(device, creds, commands_to_push, dry_run=False, connector=None):
    """
    Connects to a single device, captures pre-state, pushes config, and captures post-state.
    Supports injecting an optional connector for unit tests/mocking.
    """
    hostname = device["hostname"]
    ip = device["ip"]
    logger.info(f"--- Processing {hostname} ({ip}) ---")

    if dry_run:
        logger.info(f"[DRY-RUN] Would push {len(commands_to_push)} commands to {hostname}:")
        for cmd in commands_to_push[:5]:
            logger.info(f"  [CMD] {cmd}")
        if len(commands_to_push) > 5:
            logger.info(f"  ... and {len(commands_to_push) - 5} more commands.")
        return True

    # Real connection via Netmiko or injected mock connector
    username, password, secret = creds
    device_params = {
        "device_type": device.get("device_type", "cisco_ios"),
        "host": ip,
        "username": username,
        "password": password,
        "secret": secret,
        "port": device.get("ssh_port", 22),
        "timeout": 15,
    }

    net_connect = None
    try:
        if connector:
            net_connect = connector(device_params)
        else:
            if ConnectHandler is None:
                raise RuntimeError("netmiko is not installed. Run: pip install -r automation/requirements.txt")
            net_connect = ConnectHandler(**device_params)
            net_connect.enable()

        # Step 1: Pre-change backup
        logger.info(f"[{hostname}] Capturing pre-change running-config...")
        pre_cfg = net_connect.send_command("show running-config")
        pre_int = net_connect.send_command("show ip interface brief")
        save_backup(hostname, "PRE", pre_cfg, pre_int)

        # Step 2: Push commands
        logger.info(f"[{hostname}] Applying {len(commands_to_push)} configuration commands...")
        output = net_connect.send_config_set(commands_to_push)
        logger.debug(f"[{hostname}] Config output:\n{output}")

        # Step 3: Save running-config to startup-config
        if hasattr(net_connect, "save_config"):
            net_connect.save_config()

        # Step 4: Post-change backup
        logger.info(f"[{hostname}] Capturing post-change running-config...")
        post_cfg = net_connect.send_command("show running-config")
        post_int = net_connect.send_command("show ip interface brief")
        save_backup(hostname, "POST", post_cfg, post_int)

        logger.info(f"[{hostname}] SUCCESSFULLY PROVISIONED!")
        return True

    except NetmikoTimeoutException as e:
        logger.error(f"[{hostname}] TIMEOUT connecting to {ip}: {e}")
        return False
    except NetmikoAuthenticationException as e:
        logger.error(f"[{hostname}] AUTHENTICATION FAILED for {ip}: {e}")
        return False
    except Exception as e:
        logger.error(f"[{hostname}] FAILED: {str(e)}")
        return False
    finally:
        if net_connect and hasattr(net_connect, "disconnect"):
            net_connect.disconnect()


def main():
    parser = argparse.ArgumentParser(description="TVI Network Automation Provisioning Engine")
    parser.add_argument("--inventory", default=str(REPO_ROOT / "automation/inventory/inventory.yaml"))
    parser.add_argument("--payload", default=str(REPO_ROOT / "automation/playbooks/vlan_payload.yaml"))
    parser.add_argument("--dry-run", action="store_true", help="Perform plan/simulation without touching devices")
    parser.add_argument("--device", help="Target a specific hostname only")
    args = parser.parse_args()

    logger.info("=" * 65)
    logger.info("TVI Enterprise Network Automation Suite — Phase 4")
    logger.info("=" * 65)

    try:
        inv_data = load_yaml(args.inventory)
        devices = inv_data.get("devices", [])
        payload = load_yaml(args.payload)
    except Exception as e:
        logger.error(f"Failed to load configuration files: {e}")
        sys.exit(1)

    if args.device:
        devices = [d for d in devices if d["hostname"] == args.device]
        if not devices:
            logger.error(f"Target device {args.device} not found in inventory!")
            sys.exit(1)

    creds = None
    if not args.dry_run:
        creds = get_credentials()

    success_count = 0
    fail_count = 0

    for dev in devices:
        dev_commands = build_device_commands(dev, payload)
        ok = process_device(dev, creds, dev_commands, dry_run=args.dry_run)
        if ok:
            success_count += 1
        else:
            fail_count += 1

    logger.info("=" * 65)
    logger.info(f"EXECUTION SUMMARY: Total={len(devices)}, Success={success_count}, Failed={fail_count}")
    logger.info("=" * 65)

    if fail_count > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
