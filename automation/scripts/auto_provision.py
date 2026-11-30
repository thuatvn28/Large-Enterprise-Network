#!/usr/bin/env python3
"""
auto_provision.py — TVI Enterprise Network Automation Provisioning Engine
Author: TVI Network Architecture & Engineering Team
Features:
- External YAML inventory & payload loading
- Zero hardcoded credentials (Env variables / secure getpass fallback)
- Timestamped Pre-change & Post-change backups (running-config & ip int brief) with secret masking
- Safe named AAA VTY list (never locks out local console 0) & dynamic VLAN provisioning
- True application-level idempotency (inspects running-config and skips unneeded re-configurations)
- Per-device fault tolerance (NetmikoTimeoutException / NetmikoAuthenticationException)
- Dry-run mode for safe execution planning
"""

import argparse
import getpass
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path
import yaml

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
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("TVI-AutoProvision")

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


def mask_sensitive_data(config_text):
    """Redacts sensitive credentials, secrets, and PSKs before writing backups to disk."""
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
        secret = password

    return username, password, secret


def generate_baseline_commands(payload):
    """
    Generates commands for baseline settings (Named AAA VTY, NTP, Syslog, Banner, VTY).
    Uses a named AAA authentication list 'TVI-VTY-AUTH' applied only to VTY lines so
    GNS3 Console 0 is never locked out during lab emergencies.
    """
    cmds = [
        "aaa new-model",
        "aaa authentication login TVI-VTY-AUTH local",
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
    t = baseline.get("exec_timeout_minutes", 10)
    cmds.extend([
        "line vty 0 4",
        " login authentication TVI-VTY-AUTH",
        f" exec-timeout {t} 0",
        "line vty 5 15",
        " login authentication TVI-VTY-AUTH",
        f" exec-timeout {t} 0",
    ])
    return cmds


def generate_vlan_commands(payload):
    """Generates standard corporate VLAN configuration commands."""
    cmds = []
    for vlan in payload.get("standard_vlans", []):
        vid = vlan["id"]
        vname = vlan["name"]
        cmds.append(f"vlan {vid}")
        cmds.append(f" name {vname}")
    return cmds


def build_device_commands(device, payload):
    """Builds role-aware command set (L2 VLAN database pushed only to Campus/Access Switches)."""
    cmds = list(generate_baseline_commands(payload))
    role = str(device.get("role", "")).lower()
    if "switch" in role or not role:
        cmds.extend(generate_vlan_commands(payload))
    return cmds


def filter_missing_commands(commands_to_push, running_cfg):
    """
    Application-level idempotency check: inspects pre-change running-config and returns
    only configuration blocks not yet present on the target device.
    """
    if not running_cfg:
        return list(commands_to_push)

    missing = []
    i = 0
    n = len(commands_to_push)
    while i < n:
        cmd = commands_to_push[i]
        # Group parent + indented child lines as an atomic block (e.g., vlan X / name Y, line vty / ...)
        block = [cmd]
        while i + 1 < n and commands_to_push[i + 1].startswith(" "):
            i += 1
            block.append(commands_to_push[i])

        if cmd.startswith("banner motd"):
            if "PROPRIETARY SYSTEM - TECHVIET INNOVATIONS" not in running_cfg and "banner motd" not in running_cfg:
                missing.extend(block)
        elif len(block) == 1:
            if cmd.strip() not in running_cfg:
                missing.append(cmd)
        else:
            # Check if parent header and all child statements exist in running_cfg
            parent_re = re.escape(block[0].strip())
            children_present = all(child.strip() in running_cfg for child in block[1:])
            if not (re.search(rf"(?m)^{parent_re}\b", running_cfg) and children_present):
                missing.extend(block)
        i += 1

    return missing


def save_backup(hostname, phase_tag, running_cfg, int_brief, output_dir=None):
    """Saves timestamped, credential-redacted backup files."""
    target_dir = Path(output_dir) if output_dir else BACKUPS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    cfg_file = target_dir / f"{hostname}_{phase_tag}_config_{timestamp}.cfg"
    int_file = target_dir / f"{hostname}_{phase_tag}_interfaces_{timestamp}.txt"

    cfg_file.write_text(mask_sensitive_data(running_cfg), encoding="utf-8")
    int_file.write_text(int_brief, encoding="utf-8")

    logger.info(f"[{hostname}] Backup saved: {cfg_file.name}")
    return cfg_file, int_file


def process_device(device, creds, commands_to_push, dry_run=False, connector=None, backup_dir=None):
    """
    Connects to a single device, captures pre-state, applies only missing commands (idempotent),
    saves startup-config, and captures post-state.
    """
    hostname = device["hostname"]
    ip = device["ip"]
    logger.info(f"--- Processing {hostname} ({ip}) ---")

    if dry_run:
        logger.info(f"[DRY-RUN] Would evaluate {len(commands_to_push)} commands on {hostname}:")
        for cmd in commands_to_push[:5]:
            logger.info(f"  [CMD] {cmd}")
        if len(commands_to_push) > 5:
            logger.info(f"  ... and {len(commands_to_push) - 5} more commands.")
        return True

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

        # Step 1: Pre-change state capture & backup
        logger.info(f"[{hostname}] Capturing pre-change running-config...")
        pre_cfg = net_connect.send_command("show running-config")
        pre_int = net_connect.send_command("show ip interface brief")
        save_backup(hostname, "PRE", pre_cfg, pre_int, output_dir=backup_dir)

        # Step 2: Idempotent delta calculation & push
        delta_cmds = filter_missing_commands(commands_to_push, pre_cfg)
        if not delta_cmds:
            logger.info(f"[{hostname}] [IDEMPOTENT-SKIP] Device already compliant — 0 changes needed.")
        else:
            logger.info(f"[{hostname}] Applying {len(delta_cmds)}/{len(commands_to_push)} missing commands...")
            output = net_connect.send_config_set(delta_cmds)
            logger.debug(f"[{hostname}] Config output:\n{output}")
            if hasattr(net_connect, "save_config"):
                net_connect.save_config()

        # Step 3: Post-change state capture & backup
        logger.info(f"[{hostname}] Capturing post-change running-config...")
        post_cfg = net_connect.send_command("show running-config")
        post_int = net_connect.send_command("show ip interface brief")
        save_backup(hostname, "POST", post_cfg, post_int, output_dir=backup_dir)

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

    sys.exit(1 if fail_count > 0 else 0)


if __name__ == "__main__":
    main()
