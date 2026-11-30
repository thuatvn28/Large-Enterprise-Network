#!/usr/bin/env python3
"""
validate_ip_plan.py
Kiểm tra toán học 100% các dải IPv4 và IPv6 của toàn bộ hạ tầng TVI:
1. Đảm bảo 0% subnet overlapping trên toàn bộ VLANs, WAN/IXP, Internal/DC P2P, Tunnels và Loopbacks.
2. Kiểm tra dung lượng khả dụng (usable hosts) đáp ứng mục tiêu quy mô 2030.
3. Kiểm tra tính hợp lệ của Virtual Gateway (.1), HSRP IP (.2/.3) và phân hoạch IPv6.
"""

import ipaddress
import sys

IPV4_VLAN_SUBNETS = [
    # HCMC HQ (10.10.0.0/16)
    {"site": "HCMC", "vlan": 40, "name": "CORP_USERS", "network": "10.10.0.0/19", "gw": "10.10.0.1", "p1": "10.10.0.2", "p2": "10.10.0.3", "min_hosts": 8000},
    {"site": "HCMC", "vlan": 80, "name": "SERVER_DC", "network": "10.10.32.0/22", "gw": "10.10.32.1", "p1": "10.10.32.2", "p2": "10.10.32.3", "min_hosts": 1000},
    {"site": "HCMC", "vlan": 70, "name": "IOT", "network": "10.10.36.0/22", "gw": "10.10.36.1", "p1": "10.10.36.2", "p2": "10.10.36.3", "min_hosts": 1000},
    {"site": "HCMC", "vlan": 50, "name": "VOICE", "network": "10.10.40.0/23", "gw": "10.10.40.1", "p1": "10.10.40.2", "p2": "10.10.40.3", "min_hosts": 500},
    {"site": "HCMC", "vlan": 60, "name": "GUEST", "network": "10.10.42.0/23", "gw": "10.10.42.1", "p1": "10.10.42.2", "p2": "10.10.42.3", "min_hosts": 500},
    {"site": "HCMC", "vlan": 99, "name": "MANAGEMENT", "network": "10.10.44.0/24", "gw": "10.10.44.1", "p1": "10.10.44.2", "p2": "10.10.44.3", "min_hosts": 250},
    {"site": "HCMC", "vlan": 10, "name": "EXEC_FINANCE", "network": "10.10.48.0/24", "gw": "10.10.48.1", "p1": "10.10.48.2", "p2": "10.10.48.3", "min_hosts": 250},

    # Hanoi R&D (10.20.0.0/16)
    {"site": "Hanoi", "vlan": 20, "name": "RND_ENGINEERING", "network": "10.20.0.0/19", "gw": "10.20.0.1", "p1": "10.20.0.2", "p2": "10.20.0.3", "min_hosts": 8000},
    {"site": "Hanoi", "vlan": 80, "name": "SERVER_AI", "network": "10.20.32.0/22", "gw": "10.20.32.1", "p1": "10.20.32.2", "p2": "10.20.32.3", "min_hosts": 1000},
    {"site": "Hanoi", "vlan": 70, "name": "IOT", "network": "10.20.36.0/22", "gw": "10.20.36.1", "p1": "10.20.36.2", "p2": "10.20.36.3", "min_hosts": 1000},
    {"site": "Hanoi", "vlan": 50, "name": "VOICE", "network": "10.20.40.0/23", "gw": "10.20.40.1", "p1": "10.20.40.2", "p2": "10.20.40.3", "min_hosts": 500},
    {"site": "Hanoi", "vlan": 60, "name": "GUEST", "network": "10.20.42.0/23", "gw": "10.20.42.1", "p1": "10.20.42.2", "p2": "10.20.42.3", "min_hosts": 500},
    {"site": "Hanoi", "vlan": 99, "name": "MANAGEMENT", "network": "10.20.44.0/24", "gw": "10.20.44.1", "p1": "10.20.44.2", "p2": "10.20.44.3", "min_hosts": 250},

    # Da Nang Logistics (10.30.0.0/16)
    {"site": "Da Nang", "vlan": 70, "name": "IOT_WAREHOUSE", "network": "10.30.0.0/18", "gw": "10.30.0.1", "p1": "10.30.0.2", "p2": "10.30.0.3", "min_hosts": 16000},
    {"site": "Da Nang", "vlan": 30, "name": "LOGISTICS_OPS", "network": "10.30.64.0/20", "gw": "10.30.64.1", "p1": "10.30.64.2", "p2": "10.30.64.3", "min_hosts": 4000},
    {"site": "Da Nang", "vlan": 80, "name": "SERVER_WMS", "network": "10.30.80.0/22", "gw": "10.30.80.1", "p1": "10.30.80.2", "p2": "10.30.80.3", "min_hosts": 1000},
    {"site": "Da Nang", "vlan": 50, "name": "VOICE", "network": "10.30.84.0/23", "gw": "10.30.84.1", "p1": "10.30.84.2", "p2": "10.30.84.3", "min_hosts": 500},
    {"site": "Da Nang", "vlan": 60, "name": "GUEST", "network": "10.30.86.0/23", "gw": "10.30.86.1", "p1": "10.30.86.2", "p2": "10.30.86.3", "min_hosts": 500},
    {"site": "Da Nang", "vlan": 99, "name": "MANAGEMENT", "network": "10.30.88.0/24", "gw": "10.30.88.1", "p1": "10.30.88.2", "p2": "10.30.88.3", "min_hosts": 250},
]

IPV4_WAN_LINKS = [
    # Dual-ISP & IXP Links (/30)
    {"name": "HCMC-EDGE to ISP-A", "network": "10.255.1.0/30", "ip_a": "10.255.1.1", "ip_b": "10.255.1.2"},
    {"name": "HCMC-EDGE to ISP-B", "network": "10.255.1.4/30", "ip_a": "10.255.1.5", "ip_b": "10.255.1.6"},
    {"name": "HANOI-EDGE to ISP-A", "network": "10.255.2.0/30", "ip_a": "10.255.2.1", "ip_b": "10.255.2.2"},
    {"name": "HANOI-EDGE to ISP-B", "network": "10.255.2.4/30", "ip_a": "10.255.2.5", "ip_b": "10.255.2.6"},
    {"name": "DANANG-EDGE to ISP-A", "network": "10.255.3.0/30", "ip_a": "10.255.3.1", "ip_b": "10.255.3.2"},
    {"name": "DANANG-EDGE to ISP-B", "network": "10.255.3.4/30", "ip_a": "10.255.3.5", "ip_b": "10.255.3.6"},
    {"name": "ISP-A to ISP-B IXP", "network": "10.255.100.0/30", "ip_a": "10.255.100.1", "ip_b": "10.255.100.2"},

    # Internal Core-Edge & Data Center Spine-Leaf Links (/30)
    {"name": "HCMC-CORE01 to HCMC-EDGE", "network": "10.255.10.0/30", "ip_a": "10.255.10.1", "ip_b": "10.255.10.2"},
    {"name": "HCMC-CORE02 to HCMC-EDGE", "network": "10.255.10.4/30", "ip_a": "10.255.10.5", "ip_b": "10.255.10.6"},
    {"name": "HCMC-CORE01 to DC-SPINE01", "network": "10.255.11.0/30", "ip_a": "10.255.11.1", "ip_b": "10.255.11.2"},
    {"name": "HCMC-CORE02 to DC-SPINE01", "network": "10.255.11.4/30", "ip_a": "10.255.11.5", "ip_b": "10.255.11.6"},
    {"name": "DC-SPINE01 to DC-LEAF01", "network": "10.255.12.0/30", "ip_a": "10.255.12.1", "ip_b": "10.255.12.2"},
    {"name": "HANOI-CORE01 to HANOI-EDGE", "network": "10.255.20.0/30", "ip_a": "10.255.20.1", "ip_b": "10.255.20.2"},
    {"name": "HANOI-CORE02 to HANOI-EDGE", "network": "10.255.20.4/30", "ip_a": "10.255.20.5", "ip_b": "10.255.20.6"},
    {"name": "DANANG-CORE01 to DANANG-EDGE", "network": "10.255.30.0/30", "ip_a": "10.255.30.1", "ip_b": "10.255.30.2"},
    {"name": "DANANG-CORE02 to DANANG-EDGE", "network": "10.255.30.4/30", "ip_a": "10.255.30.5", "ip_b": "10.255.30.6"},
]

IPV4_TUNNEL_LINKS = [
    {"name": "Primary Tunnel12 HCMC-Hanoi (ISP-A)", "network": "10.253.12.0/30", "ip_a": "10.253.12.1", "ip_b": "10.253.12.2"},
    {"name": "Primary Tunnel13 HCMC-Danang (ISP-A)", "network": "10.253.13.0/30", "ip_a": "10.253.13.1", "ip_b": "10.253.13.2"},
    {"name": "Primary Tunnel23 Hanoi-Danang (ISP-A)", "network": "10.253.23.0/30", "ip_a": "10.253.23.1", "ip_b": "10.253.23.2"},
    {"name": "Backup Tunnel112 HCMC-Hanoi (ISP-B)", "network": "10.253.112.0/30", "ip_a": "10.253.112.1", "ip_b": "10.253.112.2"},
    {"name": "Backup Tunnel113 HCMC-Danang (ISP-B)", "network": "10.253.113.0/30", "ip_a": "10.253.113.1", "ip_b": "10.253.113.2"},
    {"name": "Backup Tunnel123 Hanoi-Danang (ISP-B)", "network": "10.253.123.0/30", "ip_a": "10.253.123.1", "ip_b": "10.253.123.2"},
]

IPV4_LOOPBACK_BLOCKS = [
    ("HCMC Loopbacks", "10.254.10.0/24"),
    ("Hanoi Loopbacks", "10.254.20.0/24"),
    ("Da Nang Loopbacks", "10.254.30.0/24"),
    ("ISP-A Loopback", "10.254.101.1/32"),
    ("ISP-B Loopback", "10.254.102.1/32"),
]

IPV6_SITE_AND_INFRA_BLOCKS = [
    ("HCMC HQ Site Block", "2001:db8:10::/48"),
    ("Hanoi R&D Site Block", "2001:db8:20::/48"),
    ("Da Nang Logistics Site Block", "2001:db8:30::/48"),
    ("IPsec Overlay Tunnels", "2001:db8:fffd::/48"),
    ("Router Loopbacks", "2001:db8:fffe::/64"),
    ("WAN & Internal P2P Underlay", "2001:db8:ffff::/48"),
]


def validate_all():
    errors = []
    all_v4 = []

    print("[*] Bắt đầu kiểm tra toán học tính toàn vẹn IPv4 & IPv6 (Overlap & Capacity check)...")

    for item in IPV4_VLAN_SUBNETS:
        net = ipaddress.ip_network(item["network"])
        all_v4.append((net, f"{item['site']} VLAN {item['vlan']} ({item['name']})"))
        for role, addr in [("GW", item["gw"]), ("HSRP1", item["p1"]), ("HSRP2", item["p2"])]:
            if ipaddress.ip_address(addr) not in net:
                errors.append(f"{role} {addr} không thuộc subnet {net}")
        usable = net.num_addresses - 2
        if usable < item["min_hosts"]:
            errors.append(f"Subnet {net} chỉ có {usable} usable hosts < {item['min_hosts']}")

    for item in IPV4_WAN_LINKS:
        net = ipaddress.ip_network(item["network"])
        all_v4.append((net, f"P2P {item['name']}"))
        if ipaddress.ip_address(item["ip_a"]) not in net or ipaddress.ip_address(item["ip_b"]) not in net:
            errors.append(f"IP {item['ip_a']}/{item['ip_b']} không thuộc P2P subnet {net}")

    for item in IPV4_TUNNEL_LINKS:
        net = ipaddress.ip_network(item["network"])
        all_v4.append((net, f"Overlay {item['name']}"))
        if ipaddress.ip_address(item["ip_a"]) not in net or ipaddress.ip_address(item["ip_b"]) not in net:
            errors.append(f"IP {item['ip_a']}/{item['ip_b']} không thuộc Tunnel subnet {net}")

    for desc, cidr in IPV4_LOOPBACK_BLOCKS:
        all_v4.append((ipaddress.ip_network(cidr), desc))

    for i in range(len(all_v4)):
        for j in range(i + 1, len(all_v4)):
            n1, d1 = all_v4[i]
            n2, d2 = all_v4[j]
            if n1.overlaps(n2):
                errors.append(f"IPv4 OVERLAP: {n1} ({d1}) trùng với {n2} ({d2})")

    v6_nets = [(ipaddress.ip_network(c), d) for d, c in IPV6_SITE_AND_INFRA_BLOCKS]
    for i in range(len(v6_nets)):
        for j in range(i + 1, len(v6_nets)):
            n1, d1 = v6_nets[i]
            n2, d2 = v6_nets[j]
            if n1.overlaps(n2):
                errors.append(f"IPv6 OVERLAP: {n1} ({d1}) trùng với {n2} ({d2})")

    if errors:
        print(f"\n[!] PHÁT HIỆN {len(errors)} LỖI:")
        for err in errors:
            print(f"  - {err}")
        return False

    print(f"[OK] Đã kiểm tra {len(all_v4)} dải mạng IPv4 và {len(v6_nets)} khối IPv6: 0% OVERLAPPING, dung lượng & gateway ĐẠT 100%!")
    return True


if __name__ == "__main__":
    if not validate_all():
        sys.exit(1)
