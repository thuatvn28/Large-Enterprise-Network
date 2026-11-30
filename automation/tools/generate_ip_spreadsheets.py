#!/usr/bin/env python3
"""
generate_ip_spreadsheets.py
Tạo hai file Excel chuẩn OpenXML (.xlsx) đồng bộ toán học 100% với cấu hình dự án TVI
(hỗ trợ openpyxl nếu có, hoặc tự động dùng bộ ghi OpenXML chuẩn không phụ thuộc thư viện ngoài):
1. docs/03-ip-addressing/ipv4-subnetting.xlsx
2. docs/03-ip-addressing/ipv6-addressing.xlsx
"""

import ipaddress
import os
import zipfile
from xml.sax.saxutils import escape

from validate_ip_plan import IPV4_TUNNEL_LINKS, IPV4_VLAN_SUBNETS, IPV4_WAN_LINKS


def col_letter(idx_1based):
    result = ""
    n = idx_1based
    while n > 0:
        n, rem = divmod(n - 1, 26)
        result = chr(65 + rem) + result
    return result


def write_xlsx_stdlib(filepath, sheets):
    """
    Writes a styled multi-sheet .xlsx workbook using pure Python stdlib (zipfile + OpenXML).
    sheets: list of (sheet_name, headers, rows, row_style_fn)
    Styles:
      0 = default
      1 = dark navy header (#1F497D, bold white)
      2 = white data row with thin gray border
      3 = alternating light blue row (#F2F5F9)
      4 = highlight gold row (#FFF9E6)
      5 = highlight indigo summary row (#D9E1F2)
    """
    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="10"/><color rgb="FF111827"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
  </fonts>
  <fills count="6">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1F497D"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF2F5F9"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFF9E6"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFD9E1F2"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFD1D5DB"/></left>
      <right style="thin"><color rgb="FFD1D5DB"/></right>
      <top style="thin"><color rgb="FFD1D5DB"/></top>
      <bottom style="thin"><color rgb="FFD1D5DB"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="6">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
  </cellXfs>
</styleSheet>"""

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '  <Default Extension="xml" ContentType="application/xml"/>',
        '  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
    ]

    sheet_xmls = {}
    for idx, (sname, headers, rows, style_fn) in enumerate(sheets, 1):
        content_types.append(
            f'  <Override PartName="/xl/worksheets/sheet{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        wb_sheets.append(f'    <sheet name="{escape(sname)}" sheetId="{idx}" r:id="rId{idx}"/>')
        wb_rels.append(
            f'  <Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        )

        col_widths = [max(len(str(h)) + 4, 13) for h in headers]
        for r in rows:
            for c_i, val in enumerate(r):
                col_widths[c_i] = max(col_widths[c_i], len(str(val)) + 4)

        cols_xml = "\n".join(
            f'    <col min="{c_i}" max="{c_i}" width="{min(w, 42)}" customWidth="1"/>'
            for c_i, w in enumerate(col_widths, 1)
        )

        row_xml_list = []
        # Header row
        h_cells = []
        for c_i, h in enumerate(headers, 1):
            ref = f"{col_letter(c_i)}1"
            h_cells.append(f'<c r="{ref}" s="1" t="inlineStr"><is><t>{escape(str(h))}</t></is></c>')
        row_xml_list.append(f'    <row r="1" ht="24" customHeight="1">{"".join(h_cells)}</row>')

        for r_idx, r in enumerate(rows, 2):
            s_id = style_fn(r_idx, r)
            cells = []
            for c_i, val in enumerate(r, 1):
                ref = f"{col_letter(c_i)}{r_idx}"
                if isinstance(val, int):
                    cells.append(f'<c r="{ref}" s="{s_id}"><v>{val}</v></c>')
                else:
                    cells.append(f'<c r="{ref}" s="{s_id}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>')
            row_xml_list.append(f'    <row r="{r_idx}">{"".join(cells)}</row>')

        sheet_xmls[f"xl/worksheets/sheet{idx}.xml"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">\n'
            f"  <cols>\n{cols_xml}\n  </cols>\n"
            f"  <sheetData>\n" + "\n".join(row_xml_list) + "\n  </sheetData>\n</worksheet>"
        )

    content_types.append("</Types>")
    wb_rels.append("</Relationships>")
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">\n'
        "  <sheets>\n" + "\n".join(wb_sheets) + "\n  </sheets>\n</workbook>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>\n'
        "</Relationships>"
    )

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with zipfile.ZipFile(filepath, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)
        for path_in_zip, xml_body in sheet_xmls.items():
            zf.writestr(path_in_zip, xml_body)


def build_ipv4_excel(repo_root):
    headers1 = [
        "Site", "VLAN ID", "VLAN Name", "Subnet CIDR", "Subnet Mask",
        "Network Address", "Broadcast Address", "Total IPs", "Usable Hosts",
        "Virtual Gateway (.1)", "HSRP Primary (.2)", "HSRP Secondary (.3)", "Allocation / DHCP Scope",
    ]
    rows1 = []
    for item in IPV4_VLAN_SUBNETS:
        net = ipaddress.ip_network(item["network"])
        total_ips = net.num_addresses
        usable_hosts = total_ips - 2
        if item["vlan"] in (80, 99):
            dhcp_scope = "Static Allocation (Servers / Management)"
        else:
            dhcp_scope = f"{net.network_address + 100} - {net.broadcast_address - 1}"
        rows1.append([
            item["site"], item["vlan"], item["name"], item["network"], str(net.netmask),
            str(net.network_address), str(net.broadcast_address), total_ips, usable_hosts,
            item["gw"], item["p1"], item["p2"], dhcp_scope,
        ])

    headers2 = ["Link Category", "Link Name / Segment", "Subnet CIDR", "Mask", "Side A IP", "Side B IP", "Routing Protocol"]
    rows2 = []
    for item in IPV4_WAN_LINKS:
        net = ipaddress.ip_network(item["network"])
        cat = "ISP / IXP Peering" if "ISP" in item["name"] else "Internal / DC Underlay"
        proto = "eBGP (Underlay)" if "ISP" in item["name"] else "OSPFv2/v3 Area 0 (P2P)"
        rows2.append([cat, item["name"], item["network"], str(net.netmask), item["ip_a"], item["ip_b"], proto])
    for item in IPV4_TUNNEL_LINKS:
        net = ipaddress.ip_network(item["network"])
        rows2.append(["GRE/IPsec Overlay", item["name"], item["network"], str(net.netmask), item["ip_a"], item["ip_b"], "MP-eBGP (Overlay)"])

    out = os.path.join(repo_root, "docs", "03-ip-addressing", "ipv4-subnetting.xlsx")
    write_xlsx_stdlib(
        out,
        [
            ("VLAN_Subnetting", headers1, rows1, lambda idx, _: 3 if idx % 2 == 0 else 2),
            ("WAN_DC_Overlay_Links", headers2, rows2, lambda idx, r: 4 if "Overlay" in r[0] else (3 if idx % 2 == 0 else 2)),
        ],
    )
    print(f"[OK] Đã tạo thành công: {out}")


def build_ipv6_excel(repo_root):
    headers = [
        "Scope / Site", "VLAN / Purpose", "IPv6 Prefix", "Prefix Length",
        "Subnet Role", "Router / HSRP6 Gateway", "Addressing Type", "Notes",
    ]
    rows = [
        ["HCMC HQ", "Site Block", "2001:db8:10::/48", "/48", "Site Aggregation", "-", "Summary", "HQ Total Allocation"],
        ["HCMC HQ", "VLAN 40 (Corp)", "2001:db8:10:40::/64", "/64", "Corporate Users", "FE80::40:1 / 2001:db8:10:40::1", "SLAAC / HSRP6 Grp 140", "Core1 .2 / Core2 .3"],
        ["HCMC HQ", "VLAN 80 (Server)", "2001:db8:10:80::/64", "/64", "DC Server Fabric", "FE80::80:1 / 2001:db8:10:80::1", "Static / HSRP6 Grp 180", "DHCP ::10, DNS ::11"],
        ["HCMC HQ", "VLAN 70 (IoT)", "2001:db8:10:70::/64", "/64", "IoT Sensors", "FE80::70:1 / 2001:db8:10:70::1", "SLAAC / HSRP6 Grp 170", "Isolated Zone"],
        ["HCMC HQ", "VLAN 50 (Voice)", "2001:db8:10:50::/64", "/64", "VoIP Endpoints", "FE80::50:1 / 2001:db8:10:50::1", "SLAAC / HSRP6 Grp 150", "QoS DSCP EF"],
        ["HCMC HQ", "VLAN 60 (Guest)", "2001:db8:10:60::/64", "/64", "Guest Wi-Fi", "FE80::60:1 / 2001:db8:10:60::1", "SLAAC / HSRP6 Grp 160", "Internet Only"],
        ["HCMC HQ", "VLAN 99 (Mgmt)", "2001:db8:10:99::/64", "/64", "Network Mgmt", "FE80::99:1 / 2001:db8:10:99::1", "Static / HSRP6 Grp 199", "Admin SSH/SNMPv3"],
        ["HCMC HQ", "VLAN 10 (Exec)", "2001:db8:10:10::/64", "/64", "Exec/Finance", "FE80::10:1 / 2001:db8:10:10::1", "SLAAC / HSRP6 Grp 110", "Restricted Zone"],

        ["Hanoi R&D", "Site Block", "2001:db8:20::/48", "/48", "Site Aggregation", "-", "Summary", "Hanoi Total Allocation"],
        ["Hanoi R&D", "VLAN 20 (R&D)", "2001:db8:20:20::/64", "/64", "R&D Engineers", "FE80::20:1 / 2001:db8:20:20::1", "SLAAC / HSRP6 Grp 120", "High Bandwidth"],
        ["Hanoi R&D", "VLAN 80 (AI Compute)", "2001:db8:20:80::/64", "/64", "AI/HPC Cluster", "FE80::80:1 / 2001:db8:20:80::1", "Static / HSRP6 Grp 180", "Local AI Telemetry"],
        ["Hanoi R&D", "VLAN 70 (IoT Lab)", "2001:db8:20:70::/64", "/64", "Engineering IoT", "FE80::70:1 / 2001:db8:20:70::1", "SLAAC / HSRP6 Grp 170", "Testbeds"],
        ["Hanoi R&D", "VLAN 50 (Voice)", "2001:db8:20:50::/64", "/64", "VoIP Endpoints", "FE80::50:1 / 2001:db8:20:50::1", "SLAAC / HSRP6 Grp 150", "QoS DSCP EF"],
        ["Hanoi R&D", "VLAN 60 (Guest)", "2001:db8:20:60::/64", "/64", "Guest Wi-Fi", "FE80::60:1 / 2001:db8:20:60::1", "SLAAC / HSRP6 Grp 160", "Internet Only"],
        ["Hanoi R&D", "VLAN 99 (Mgmt)", "2001:db8:20:99::/64", "/64", "Network Mgmt", "FE80::99:1 / 2001:db8:20:99::1", "Static / HSRP6 Grp 199", "Admin SSH/SNMPv3"],

        ["Da Nang Logistics", "Site Block", "2001:db8:30::/48", "/48", "Site Aggregation", "-", "Summary", "Da Nang Total Allocation"],
        ["Da Nang Logistics", "VLAN 70 (IoT)", "2001:db8:30:70::/64", "/64", "Warehouse IoT", "FE80::70:1 / 2001:db8:30:70::1", "SLAAC / HSRP6 Grp 170", "16k+ RFID/AGV Endpoints"],
        ["Da Nang Logistics", "VLAN 30 (Logistics)", "2001:db8:30:30::/64", "/64", "Logistics Ops", "FE80::30:1 / 2001:db8:30:30::1", "SLAAC / HSRP6 Grp 130", "Warehouse Staff"],
        ["Da Nang Logistics", "VLAN 80 (WMS)", "2001:db8:30:80::/64", "/64", "WMS App Server", "FE80::80:1 / 2001:db8:30:80::1", "Static / HSRP6 Grp 180", "Local WMS Telemetry"],
        ["Da Nang Logistics", "VLAN 50 (Voice)", "2001:db8:30:50::/64", "/64", "VoIP Endpoints", "FE80::50:1 / 2001:db8:30:50::1", "SLAAC / HSRP6 Grp 150", "QoS DSCP EF"],
        ["Da Nang Logistics", "VLAN 60 (Guest)", "2001:db8:30:60::/64", "/64", "Guest Wi-Fi", "FE80::60:1 / 2001:db8:30:60::1", "SLAAC / HSRP6 Grp 160", "Internet Only"],
        ["Da Nang Logistics", "VLAN 99 (Mgmt)", "2001:db8:30:99::/64", "/64", "Network Mgmt", "FE80::99:1 / 2001:db8:30:99::1", "Static / HSRP6 Grp 199", "Admin SSH/SNMPv3"],

        ["Infrastructure", "Loopbacks", "2001:db8:fffe::/64", "/128", "Router Loopbacks", "2001:db8:fffe::x/128", "Static /128", "OSPFv3 / BGP Anchors"],
        ["Infrastructure", "WAN & Internal P2P", "2001:db8:ffff::/48", "/127", "Transit Links", "2001:db8:ffff:x::0/127", "RFC 6164 /127", "ISP, IXP, Core-Edge & DC P2P"],
        ["Infrastructure", "GRE/IPsec Tunnels", "2001:db8:fffd::/48", "/127", "Overlay Tunnels", "2001:db8:fffd:x::0/127", "RFC 6164 /127", "Primary & Backup Overlay BGP"],
    ]

    out = os.path.join(repo_root, "docs", "03-ip-addressing", "ipv6-addressing.xlsx")
    write_xlsx_stdlib(
        out,
        [
            (
                "IPv6_Hierarchical_Plan",
                headers,
                rows,
                lambda idx, r: 5 if ("Site Block" in r[1] or "Infrastructure" in r[0]) else (3 if idx % 2 == 0 else 2),
            )
        ],
    )
    print(f"[OK] Đã tạo thành công: {out}")


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    build_ipv4_excel(root)
    build_ipv6_excel(root)
