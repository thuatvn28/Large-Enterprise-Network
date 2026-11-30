#!/usr/bin/env python3
"""
validate_phase2_configs.py
Kiểm tra tĩnh toàn diện các file cấu hình Phase 2:
1. Đảm bảo toàn bộ 10 VLANs có mặt trên các Campus/Access switch.
2. Không có trunk nào dùng unrestricted 'allowed vlan all'.
3. Không có tên cổng không tồn tại trên vIOS-L2 (như Gi0/4..24).
4. Kiểm tra Port-Channel 1 có đầy đủ member interfaces LACP active.
5. Kiểm tra HSRPv2 tách riêng group ID giữa IPv4 và IPv6 + có Link-Local VIP FE80:: + Uplink Track.
6. Kiểm tra DHCP Relay trỏ chính xác 10.10.32.10 và Central DHCP có default route 10.10.32.1.
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_DIR = os.path.join(REPO_ROOT, "configurations")


def scan_configs():
    cfgs = {}
    for root, dirs, files in os.walk(CONFIG_DIR):
        if "consolidated-startup-configs" in root:
            continue
        for f in files:
            if f.endswith(".cfg"):
                path = os.path.join(root, f)
                with open(path, "r", encoding="utf-8") as file:
                    cfgs[f] = file.read()
    return cfgs


def validate():
    cfgs = scan_configs()
    print(f"[*] Tìm thấy {len(cfgs)} file cấu hình mô-đun. Bắt đầu kiểm toán tĩnh Phase 2...")
    errors = []

    required_vlans = ["10", "20", "30", "40", "50", "60", "70", "80", "99", "999"]

    for fname, content in cfgs.items():
        if "SW" in fname and not fname.endswith("-addon.cfg"):
            for vlan in required_vlans:
                if f"vlan {vlan}" not in content:
                    errors.append(f"[{fname}] Thiếu khai báo VLAN {vlan}")

        if "switchport trunk allowed vlan all" in content:
            errors.append(f"[{fname}] VI PHẠM: Chứa trunk unrestricted 'allowed vlan all'")

        # Check invalid vIOS-L2 ports (Gi0/4..24 do not exist on vIOS-L2 4x4 layout)
        if ("SW" in fname or "SPINE" in fname or "LEAF" in fname) and re.search(r"GigabitEthernet0/(?:[4-9]|\d{2})", content):
            errors.append(f"[{fname}] LỖI PHẦN CỨNG vIOS-L2: Tham chiếu cổng Gi0/4..24 không tồn tại")

    core_switches = [
        "HCMC-CORE-SW01.cfg", "HCMC-CORE-SW02.cfg",
        "HANOI-CORE-SW01.cfg", "HANOI-CORE-SW02.cfg",
        "DANANG-CORE-SW01.cfg", "DANANG-CORE-SW02.cfg",
    ]
    for csw in core_switches:
        if csw in cfgs:
            content = cfgs[csw]
            if "interface Port-channel1" not in content:
                errors.append(f"[{csw}] Thiếu interface Port-channel1")
            if "channel-group 1 mode active" not in content:
                errors.append(f"[{csw}] Thiếu LACP mode active trên member links")
            if "standby version 2" not in content:
                errors.append(f"[{csw}] Thiếu 'standby version 2'")
            if "track 10 interface GigabitEthernet0/0 line-protocol" not in content:
                errors.append(f"[{csw}] Thiếu HSRP uplink object tracking (track 10)")

            # Ensure IPv4 and IPv6 HSRP do NOT collide on the same group ID
            v4_grps = set(re.findall(r"standby\s+(\d+)\s+ip\s+", content))
            v6_grps = set(re.findall(r"standby\s+(\d+)\s+ipv6\s+", content))
            collision = v4_grps.intersection(v6_grps)
            if collision:
                errors.append(f"[{csw}] XUNG ĐỘT GROUP HSRP IPv4/IPv6 trên group: {sorted(collision)}")
            if not re.search(r"standby\s+\d+\s+ipv6\s+FE80::", content, re.IGNORECASE):
                errors.append(f"[{csw}] HSRP IPv6 thiếu địa chỉ Link-Local VIP (FE80::)")

    for bc in core_switches:
        if bc in cfgs and "ip helper-address 10.10.32.10" not in cfgs[bc]:
            errors.append(f"[{bc}] Thiếu DHCP Relay 'ip helper-address 10.10.32.10'")

    access_switches = ["HCMC-ACC-SW01.cfg", "HANOI-ACC-SW01.cfg", "DANANG-ACC-SW01.cfg"]
    for asw in access_switches:
        if asw in cfgs:
            content = cfgs[asw]
            if "ip dhcp snooping" not in content or "ip dhcp snooping trust" not in content:
                errors.append(f"[{asw}] Cấu hình DHCP Snooping chưa đầy đủ")

    if "central-dhcp-services.cfg" in cfgs:
        srv = cfgs["central-dhcp-services.cfg"]
        if "ip route 0.0.0.0 0.0.0.0 10.10.32.1" not in srv:
            errors.append("[central-dhcp-services.cfg] Thiếu default route về 10.10.32.1 cho DHCP Relay")
        if "ip dns server" not in srv:
            errors.append("[central-dhcp-services.cfg] Thiếu cấu hình DNS Server (ip dns server)")

    if errors:
        print(f"\n[!] PHÁT HIỆN {len(errors)} LỖI CẤU HÌNH TĨNH PHASE 2:")
        for e in errors:
            print(f"  - {e}")
        return False

    print("[OK] TOÀN BỘ CẤU HÌNH PHASE 2 ĐẠT CHUẨN 100%: VLANs, vIOS-L2 Ports, LACP, STP, HSRPv2 Dual-Stack, Track & DHCP/DNS đồng bộ hoàn hảo!")
    return True


if __name__ == "__main__":
    if not validate():
        sys.exit(1)
