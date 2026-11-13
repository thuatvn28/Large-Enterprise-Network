#!/usr/bin/env python3
"""
generate_ip_spreadsheets.py
Tạo hai file Excel hợp lệ, chuẩn format và formula cho dự án TVI:
1. docs/03-ip-addressing/ipv4-subnetting.xlsx
2. docs/03-ip-addressing/ipv6-addressing.xlsx
"""

import ipaddress
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from validate_ip_plan import IPV4_VLAN_SUBNETS, IPV4_WAN_LINKS, IPV4_TUNNEL_LINKS

def style_header(cell, text):
    cell.value = text
    cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def style_row(ws, row_idx, fill_color=None):
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    for col_idx in range(1, ws.max_column + 1):
        cell = ws.cell(row=row_idx, column=col_idx)
        cell.font = Font(name="Calibri", size=10)
        cell.border = thin_border
        if fill_color:
            cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")

def auto_fit_columns(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val = str(cell.value or '')
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

def build_ipv4_excel():
    wb = openpyxl.Workbook()
    
    # Sheet 1: VLAN Subnetting Plan
    ws1 = wb.active
    ws1.title = "VLAN_Subnetting"
    headers1 = [
        "Site", "VLAN ID", "VLAN Name", "Subnet CIDR", "Subnet Mask",
        "Network Address", "Broadcast Address", "Total IPs", "Usable Hosts",
        "Virtual Gateway (.1)", "HSRP Primary (.2)", "HSRP Secondary (.3)", "DHCP Scope Range"
    ]
    for col_idx, h in enumerate(headers1, 1):
        style_header(ws1.cell(row=1, column=col_idx), h)

    row_idx = 2
    for item in IPV4_VLAN_SUBNETS:
        net = ipaddress.ip_network(item["network"])
        total_ips = net.num_addresses
        usable_hosts = total_ips - 2
        net_addr = str(net.network_address)
        bcast_addr = str(net.broadcast_address)
        netmask = str(net.netmask)
        
        # Scope DHCP tính từ .100 đến broadcast - 1
        first_usable = list(net.hosts())[0]
        last_usable = list(net.hosts())[-1]
        dhcp_start = str(net.network_address + 100)
        dhcp_scope = f"{dhcp_start} - {last_usable}"

        vals = [
            item["site"], item["vlan"], item["name"], item["network"], netmask,
            net_addr, bcast_addr, total_ips, usable_hosts,
            item["gw"], item["p1"], item["p2"], dhcp_scope
        ]
        for col_idx, v in enumerate(vals, 1):
            ws1.cell(row=row_idx, column=col_idx, value=v)
        
        fill = "F2F5F9" if row_idx % 2 == 0 else "FFFFFF"
        style_row(ws1, row_idx, fill)
        row_idx += 1

    auto_fit_columns(ws1)

    # Sheet 2: WAN & Point-to-Point Links
    ws2 = wb.create_sheet(title="WAN_P2P_Links")
    headers2 = ["Link Category", "Link Name / Segment", "Subnet CIDR", "Mask", "Side A Node & IP", "Side B Node & IP", "Routing Protocol"]
    for col_idx, h in enumerate(headers2, 1):
        style_header(ws2.cell(row=1, column=col_idx), h)

    row_idx = 2
    for item in IPV4_WAN_LINKS:
        net = ipaddress.ip_network(item["network"])
        cat = "ISP Peering" if "ISP" in item["name"] else "Internal Core-Edge"
        proto = "eBGP (Underlay)" if "ISP" in item["name"] else "OSPF Area 0"
        vals = [cat, item["name"], item["network"], str(net.netmask), item["ip_a"], item["ip_b"], proto]
        for col_idx, v in enumerate(vals, 1):
            ws2.cell(row=row_idx, column=col_idx, value=v)
        fill = "F2F5F9" if row_idx % 2 == 0 else "FFFFFF"
        style_row(ws2, row_idx, fill)
        row_idx += 1

    for item in IPV4_TUNNEL_LINKS:
        net = ipaddress.ip_network(item["network"])
        vals = ["IPsec Overlay", item["name"], item["network"], str(net.netmask), item["ip_a"], item["ip_b"], "MP-eBGP (Overlay)"]
        for col_idx, v in enumerate(vals, 1):
            ws2.cell(row=row_idx, column=col_idx, value=v)
        fill = "FFF9E6"
        style_row(ws2, row_idx, fill)
        row_idx += 1

    auto_fit_columns(ws2)

    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    output_path = os.path.join(repo_root, "docs", "03-ip-addressing", "ipv4-subnetting.xlsx")
    wb.save(output_path)
    print(f"[OK] Đã tạo thành công: {output_path}")

def build_ipv6_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "IPv6_Hierarchical_Plan"

    headers = [
        "Scope / Site", "VLAN / Purpose", "IPv6 Prefix", "Prefix Length",
        "Subnet Role", "Router / Gateway Address", "Addressing Type", "Notes"
    ]
    for col_idx, h in enumerate(headers, 1):
        style_header(ws.cell(row=1, column=col_idx), h)

    ipv6_data = [
        # HCMC HQ (2001:db8:10::/48)
        ["HCMC HQ", "Site Block", "2001:db8:10::/48", "/48", "Site Aggregation", "-", "Documentation", "HQ Total Allocation"],
        ["HCMC HQ", "VLAN 40 (Corp)", "2001:db8:10:40::/64", "/64", "Corporate Users", "2001:db8:10:40::1", "SLAAC / DHCPv6", "HSRP Virtual GW .1"],
        ["HCMC HQ", "VLAN 80 (Server)", "2001:db8:10:80::/64", "/64", "DC Server Fabric", "2001:db8:10:80::1", "Static", "Servers, DNS, DHCP"],
        ["HCMC HQ", "VLAN 70 (IoT)", "2001:db8:10:70::/64", "/64", "IoT Sensors", "2001:db8:10:70::1", "DHCPv6 State", "Restricted Zone"],
        ["HCMC HQ", "VLAN 50 (Voice)", "2001:db8:10:50::/64", "/64", "VoIP Endpoints", "2001:db8:10:50::1", "DHCPv6 State", "QoS DSCP EF"],
        ["HCMC HQ", "VLAN 60 (Guest)", "2001:db8:10:60::/64", "/64", "Guest Wi-Fi", "2001:db8:10:60::1", "SLAAC", "Isolated to Internet"],
        ["HCMC HQ", "VLAN 99 (Mgmt)", "2001:db8:10:99::/64", "/64", "Network Mgmt", "2001:db8:10:99::1", "Static", "Admin SSH/SNMP"],
        ["HCMC HQ", "VLAN 10 (Exec)", "2001:db8:10:10::/64", "/64", "Exec/Finance", "2001:db8:10:10::1", "DHCPv6 State", "Secure Zone"],

        # Hanoi R&D (2001:db8:20::/48)
        ["Hanoi R&D", "Site Block", "2001:db8:20::/48", "/48", "Site Aggregation", "-", "Documentation", "Hanoi Total Allocation"],
        ["Hanoi R&D", "VLAN 20 (R&D)", "2001:db8:20:20::/64", "/64", "R&D Engineers", "2001:db8:20:20::1", "SLAAC / DHCPv6", "High Bandwidth"],
        ["Hanoi R&D", "VLAN 80 (AI Compute)", "2001:db8:20:80::/64", "/64", "AI/HPC Cluster", "2001:db8:20:80::1", "Static", "Private Cloud Services"],
        ["Hanoi R&D", "VLAN 70 (IoT Lab)", "2001:db8:20:70::/64", "/64", "Engineering IoT", "2001:db8:20:70::1", "DHCPv6 State", "Testbeds"],
        ["Hanoi R&D", "VLAN 50 (Voice)", "2001:db8:20:50::/64", "/64", "VoIP Endpoints", "2001:db8:20:50::1", "DHCPv6 State", "QoS DSCP EF"],
        ["Hanoi R&D", "VLAN 60 (Guest)", "2001:db8:20:60::/64", "/64", "Guest Wi-Fi", "2001:db8:20:60::1", "SLAAC", "Isolated to Internet"],
        ["Hanoi R&D", "VLAN 99 (Mgmt)", "2001:db8:20:99::/64", "/64", "Network Mgmt", "2001:db8:20:99::1", "Static", "Admin SSH/SNMP"],

        # Da Nang Logistics (2001:db8:30::/48)
        ["Da Nang Logistics", "Site Block", "2001:db8:30::/48", "/48", "Site Aggregation", "-", "Documentation", "Da Nang Total Allocation"],
        ["Da Nang Logistics", "VLAN 70 (IoT)", "2001:db8:30:70::/64", "/64", "Warehouse IoT", "2001:db8:30:70::1", "DHCPv6 State", "10.000+ Smart Endpoints"],
        ["Da Nang Logistics", "VLAN 30 (Logistics)", "2001:db8:30:30::/64", "/64", "Logistics Ops", "2001:db8:30:30::1", "SLAAC / DHCPv6", "Warehouse Staff"],
        ["Da Nang Logistics", "VLAN 80 (WMS)", "2001:db8:30:80::/64", "/64", "WMS App Server", "2001:db8:30:80::1", "Static", "Database & Telemetry"],
        ["Da Nang Logistics", "VLAN 50 (Voice)", "2001:db8:30:50::/64", "/64", "VoIP Endpoints", "2001:db8:30:50::1", "DHCPv6 State", "QoS DSCP EF"],
        ["Da Nang Logistics", "VLAN 60 (Guest)", "2001:db8:30:60::/64", "/64", "Guest Wi-Fi", "2001:db8:30:60::1", "SLAAC", "Isolated to Internet"],
        ["Da Nang Logistics", "VLAN 99 (Mgmt)", "2001:db8:30:99::/64", "/64", "Network Mgmt", "2001:db8:30:99::1", "Static", "Admin SSH/SNMP"],

        # WAN & Infrastructure
        ["Infrastructure", "Loopbacks", "2001:db8:fffe::/64", "/64", "Router Loopbacks", "2001:db8:fffe::x/128", "Static /128", "BGP/OSPF Router IDs"],
        ["Infrastructure", "WAN P2P / ISP", "2001:db8:ffff::/48", "/48", "Transit Links", "2001:db8:ffff:x::1/127", "Static /127", "Underlay P2P links"],
        ["Infrastructure", "IPsec Tunnels", "2001:db8:fffd::/64", "/64", "Overlay Tunnels", "2001:db8:fffd::x/127", "Static /127", "Inter-site BGP Peering"],
    ]

    for row_idx, row_data in enumerate(ipv6_data, 2):
        for col_idx, val in enumerate(row_data, 1):
            ws.cell(row=row_idx, column=col_idx, value=val)
        fill = "F2F5F9" if row_idx % 2 == 0 else "FFFFFF"
        if "Site Block" in row_data[1] or "Infrastructure" in row_data[0]:
            fill = "D9E1F2"
        style_row(ws, row_idx, fill)

    auto_fit_columns(ws)
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    output_path = os.path.join(repo_root, "docs", "03-ip-addressing", "ipv6-addressing.xlsx")
    wb.save(output_path)
    print(f"[OK] Đã tạo thành công: {output_path}")

if __name__ == "__main__":
    build_ipv4_excel()
    build_ipv6_excel()
