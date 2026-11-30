#!/usr/bin/env python3
"""
build_and_fix_configs.py
Generates mathematically consistent, Cisco IOS / vIOS / vIOS-L2 verified configurations
across all 17 infrastructure nodes (modular Phase 2/3/4 files + consolidated startup-configs).
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CFG_ROOT = REPO_ROOT / "configurations"
CONSOLIDATED_ROOT = CFG_ROOT / "consolidated-startup-configs"

VLAN_DEFS = [
    (10, "EXEC_FINANCE"),
    (20, "RND_ENGINEERING"),
    (30, "LOGISTICS_OPS"),
    (40, "CORP_USERS"),
    (50, "VOICE"),
    (60, "GUEST"),
    (70, "IOT"),
    (80, "SERVER_DC"),
    (99, "MANAGEMENT"),
    (999, "BLACKHOLE"),
]


def render_vlan_db():
    lines = []
    for vid, vname in VLAN_DEFS:
        lines.extend([f"vlan {vid}", f" name {vname}", "!"])
    return "\n".join(lines)


def render_common_header(hostname, is_l3=True):
    routing_block = "ip routing\nipv6 unicast-routing\n!" if is_l3 else "!"
    return f"""! ==============================================================================
! Device   : {hostname}
! Standard : TVI Enterprise Network Baseline (Cisco vIOS / vIOS-L2)
! Security : Replace <SECRET_REPLACE_WITH_ENV_VAR> via TVI_NET_SECRET at deploy
! Prerequisite EXEC cmd for SSH: crypto key generate rsa modulus 2048
! ==============================================================================
hostname {hostname}
!
no ip domain-lookup
ip domain-name tvi.internal
ip ssh version 2
enable secret <SECRET_REPLACE_WITH_ENV_VAR>
username admin privilege 15 secret <SECRET_REPLACE_WITH_ENV_VAR>
!
line con 0
 exec-timeout 15 0
 logging synchronous
!
line vty 0 4
 exec-timeout 15 0
 logging synchronous
 login local
 transport input ssh
!
{routing_block}"""


def render_svi(vlan_id, desc, ipv4_ip, ipv4_mask, ipv4_vip, ipv6_prefix, host_idx, pri, helper=True):
    v6_grp = 100 + vlan_id
    helper_line = " ip helper-address 10.10.32.10\n" if helper else ""
    track_v4 = " standby {0} track 10 decrement 20\n".format(vlan_id) if pri > 100 else ""
    track_v6 = " standby {0} track 10 decrement 20\n".format(v6_grp) if pri > 100 else ""
    return f"""interface Vlan{vlan_id}
 description {desc}
 ip address {ipv4_ip} {ipv4_mask}
 ipv6 address {ipv6_prefix}::{host_idx}/64
{helper_line} standby version 2
 standby {vlan_id} ip {ipv4_vip}
 standby {vlan_id} priority {pri}
 standby {vlan_id} preempt
{track_v4} standby {v6_grp} ipv6 FE80::{vlan_id}:1
 standby {v6_grp} ipv6 {ipv6_prefix}::1/64
 standby {v6_grp} priority {pri}
 standby {v6_grp} preempt
{track_v6} no shutdown
!"""


def build_core_switch_phase2(site_cfg, sw_index):
    """sw_index: 1 for CORE-SW01 (.2), 2 for CORE-SW02 (.3)."""
    hostname = f"{site_cfg['prefix']}-CORE-SW0{sw_index}"
    peer_host = f"{site_cfg['prefix']}-CORE-SW0{2 if sw_index == 1 else 1}"
    acc_host = f"{site_cfg['prefix']}-ACC-SW01"
    host_idx = 2 if sw_index == 1 else 3
    lo_ip = site_cfg["lo_sw1"] if sw_index == 1 else site_cfg["lo_sw2"]
    lo_v6 = site_cfg["lov6_sw1"] if sw_index == 1 else site_cfg["lov6_sw2"]

    pri_vlans = site_cfg["sw1_active"] if sw_index == 1 else site_cfg["sw2_active"]
    sec_vlans = site_cfg["sw2_active"] if sw_index == 1 else site_cfg["sw1_active"]
    pri_str = ",".join(str(v) for v in pri_vlans)
    sec_str = ",".join(str(v) for v in sec_vlans)
    trunk_po_vlans = ",".join(str(v) for v in site_cfg["po_vlans"])
    trunk_acc_vlans = ",".join(str(v) for v in site_cfg["acc_vlans"])

    dc_block = ""
    if site_cfg["prefix"] == "HCMC":
        dc_ip = "10.255.11.1" if sw_index == 1 else "10.255.11.5"
        dc_v6 = "2001:db8:ffff:110::0/127" if sw_index == 1 else "2001:db8:ffff:110::2/127"
        spine_port = "Gi0/1" if sw_index == 1 else "Gi0/2"
        srv_block = """interface GigabitEthernet1/1
 description HQ Central Services Server (DHCP .10 / DNS .11) on VLAN 80
 switchport mode access
 switchport access vlan 80
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface range GigabitEthernet1/2 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!""" if sw_index == 1 else """interface range GigabitEthernet1/1 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!"""
        dc_block = f"""interface GigabitEthernet1/0
 description L3 Uplink to HCMC-DC-SPINE01 {spine_port}
 no switchport
 ip address {dc_ip} 255.255.255.252
 ipv6 address {dc_v6}
 no shutdown
!"""
    else:
        srv_block = """interface range GigabitEthernet1/0 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!"""

    svi_blocks = []
    for s in site_cfg["svis"]:
        vid = s["vlan"]
        pri = 110 if vid in pri_vlans else 100
        ip_addr = s["ip1"] if sw_index == 1 else s["ip2"]
        svi_blocks.append(
            render_svi(
                vid,
                s["desc"],
                ip_addr,
                s["mask"],
                s["vip"],
                s["v6_prefix"],
                host_idx,
                pri,
                helper=s["helper"],
            )
        )

    return f"""{render_common_header(hostname, is_l3=True)}
{render_vlan_db()}
!
! Track upstream L3 interface to Edge Router for automatic HSRP failover
track 10 interface GigabitEthernet0/0 line-protocol
!
spanning-tree mode rapid-pvst
spanning-tree vlan {pri_str} root primary
spanning-tree vlan {sec_str} root secondary
!
interface Port-channel1
 description LACP Trunk to {peer_host}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_po_vlans}
 spanning-tree bpduguard disable
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to {peer_host}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_po_vlans}
 spanning-tree bpduguard disable
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to {peer_host}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_po_vlans}
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to {acc_host} Gi0/{sw_index}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_acc_vlans}
 no shutdown
!
{dc_block}interface Loopback0
 description Management & Router ID
 ip address {lo_ip} 255.255.255.255
 ipv6 address {lo_v6}/128
 no shutdown
!
{chr(10).join(svi_blocks)}
{srv_block}
"""


def build_core_switch_phase3_addon(site_cfg, sw_index):
    hostname = f"{site_cfg['prefix']}-CORE-SW0{sw_index}"
    edge_host = f"{site_cfg['prefix']}-EDGE-RTR01"
    edge_port = "Gi0/0" if sw_index == 1 else "Gi0/3"
    lo_ip = site_cfg["lo_sw1"] if sw_index == 1 else site_cfg["lo_sw2"]
    transit_net = site_cfg["edge_p2p_1_net"] if sw_index == 1 else site_cfg["edge_p2p_2_net"]
    transit_ip = site_cfg["edge_p2p_1_sw"] if sw_index == 1 else site_cfg["edge_p2p_2_sw"]
    transit_v6 = site_cfg["edge_v6_1_sw"] if sw_index == 1 else site_cfg["edge_v6_2_sw"]
    mgmt_net = site_cfg["mgmt_net"]

    dc_intf = ""
    dc_ospf_net = ""
    dc_no_passive = ""
    if site_cfg["prefix"] == "HCMC":
        dc_ip = "10.255.11.1" if sw_index == 1 else "10.255.11.5"
        dc_net = "10.255.11.0" if sw_index == 1 else "10.255.11.4"
        dc_v6 = "2001:db8:ffff:110::0/127" if sw_index == 1 else "2001:db8:ffff:110::2/127"
        spine_port = "Gi0/1" if sw_index == 1 else "Gi0/2"
        dc_intf = f"""!
interface GigabitEthernet1/0
 description To HCMC-DC-SPINE01 {spine_port} | OSPF Transit {dc_net}/30
 no switchport
 ip address {dc_ip} 255.255.255.252
 ipv6 address {dc_v6}
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
"""
        dc_ospf_net = f" network {dc_net} 0.0.0.3 area 0\n"
        dc_no_passive = " no passive-interface GigabitEthernet1/0\n"

    svi_ospf = []
    for s in site_cfg["svis"]:
        vid = s["vlan"]
        svi_ospf.append(f"interface Vlan{vid}\n ip ospf 1 area 0\n ipv6 ospf 1 area 0\n!")

    return f"""! ============================================================
! Device  : {hostname}
! Site    : {site_cfg['site_label']}
! Phase   : 3 — OSPFv2/OSPFv3 Underlay Add-On
! NOTE    : APPEND TO EXISTING PHASE 2 CONFIG
! ============================================================
!
interface GigabitEthernet0/0
 description To {edge_host} {edge_port} | OSPF Transit {transit_net}/30
 no switchport
 ip address {transit_ip} 255.255.255.252
 ipv6 address {transit_v6}
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
{dc_intf}!
interface Loopback0
 description OSPFv2/OSPFv3 Router-ID
 ip address {lo_ip} 255.255.255.255
 ip ospf 1 area 0
 ipv6 ospf 1 area 0
!
! Inter-Core OSPF backup path enabled on Vlan99 over Po1 to prevent blackhole if Gi0/0 fails
router ospf 1
 router-id {lo_ip}
 passive-interface default
 no passive-interface GigabitEthernet0/0
{dc_no_passive} no passive-interface Vlan99
 network {lo_ip} 0.0.0.0 area 0
 network {transit_net} 0.0.0.3 area 0
{dc_ospf_net} network {mgmt_net} 0.0.0.255 area 0
!
ipv6 router ospf 1
 router-id {lo_ip}
 passive-interface default
 no passive-interface GigabitEthernet0/0
{dc_no_passive} no passive-interface Vlan99
!
{chr(10).join(svi_ospf)}
end
"""


def build_core_switch_phase4_addon(site_cfg, sw_index):
    hostname = f"{site_cfg['prefix']}-CORE-SW0{sw_index}"
    guest_gw = site_cfg["guest_vip"]
    iot_gw = site_cfg["iot_vip"]
    local_srv_acl = ""
    local_srv_v6_acl = ""
    if site_cfg["prefix"] != "HCMC":
        local_srv_acl = f""" permit tcp any {site_cfg['local_srv_net']} 0.0.3.255 eq 1883
 permit tcp any {site_cfg['local_srv_net']} 0.0.3.255 eq 8883
 permit tcp any {site_cfg['local_srv_net']} 0.0.3.255 eq 443
"""
        local_srv_v6_acl = f""" permit tcp any {site_cfg['local_srv_v6']} eq 1883
 permit tcp any {site_cfg['local_srv_v6']} eq 8883
 permit tcp any {site_cfg['local_srv_v6']} eq 443
"""

    return f"""! ==============================================================================
! {hostname} — Phase 4 Add-On: Inter-VLAN ACLs & Management Hardening
! Site: {site_cfg['site_label']}
! NOTE: Append to existing Phase 2 & 3 configuration
! ==============================================================================
!
! --- ACL-GUEST-IN: Isolate Guest Wi-Fi to Internet + DHCP/DNS + Gateway Ping + HSRPv2 ---
ip access-list extended ACL-GUEST-IN
 permit udp any host 224.0.0.102 eq 1985
 permit udp any any eq bootps
 permit udp any host 10.10.32.11 eq domain
 permit tcp any host 10.10.32.11 eq domain
 permit udp any host 8.8.8.8 eq domain
 permit udp any host 1.1.1.1 eq domain
 permit icmp any host {guest_gw} echo
 deny   ip any 10.0.0.0 0.255.255.255
 permit ip any any
!
! --- ACL-IOT-IN: Isolate IoT to HQ DC & Local Site Server Telemetry (MQTT/HTTPS) + HSRPv2 ---
ip access-list extended ACL-IOT-IN
 permit udp any host 224.0.0.102 eq 1985
 permit udp any any eq bootps
 permit udp any host 10.10.32.11 eq domain
 permit icmp any host {iot_gw} echo
 permit tcp any 10.10.32.0 0.0.3.255 eq 1883
 permit tcp any 10.10.32.0 0.0.3.255 eq 8883
 permit tcp any 10.10.32.0 0.0.3.255 eq 443
{local_srv_acl} deny   ip any 10.0.0.0 0.255.255.255
 deny   ip any any
!
ipv6 access-list TVI-GUEST-V6-IN
 permit udp any host ff02::66 eq 2029
 permit icmp any any nd-ns
 permit icmp any any nd-na
 permit icmp any any router-solicitation
 permit icmp any any packet-too-big
 permit icmp any any time-exceeded
 permit icmp any any unreachable
 permit udp any any eq 546
 permit udp any any eq 547
 permit udp any host 2001:db8:10:80::11 eq domain
 permit udp any host 2001:4860:4860::8888 eq domain
 deny ipv6 any 2001:db8::/32
 permit ipv6 any any
!
ipv6 access-list TVI-IOT-V6-IN
 permit udp any host ff02::66 eq 2029
 permit icmp any any nd-ns
 permit icmp any any nd-na
 permit icmp any any router-solicitation
 permit icmp any any packet-too-big
 permit icmp any any time-exceeded
 permit icmp any any unreachable
 permit udp any any eq 546
 permit udp any any eq 547
 permit udp any host 2001:db8:10:80::11 eq domain
 permit tcp any 2001:db8:10:80::/64 eq 1883
 permit tcp any 2001:db8:10:80::/64 eq 8883
 permit tcp any 2001:db8:10:80::/64 eq 443
{local_srv_v6_acl} deny ipv6 any 2001:db8::/32
 deny ipv6 any any
!
interface Vlan60
 ip access-group ACL-GUEST-IN in
 ipv6 traffic-filter TVI-GUEST-V6-IN in
!
interface Vlan70
 ip access-group ACL-IOT-IN in
 ipv6 traffic-filter TVI-IOT-V6-IN in
!
no ip http server
no ip http secure-server
snmp-server group TVI-SNMP-GRP v3 priv access ACL-MGMT-PROTECT
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny   any
!
line vty 0 4
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
line vty 5 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""


def build_access_switch_configs(site_cfg):
    hostname = f"{site_cfg['prefix']}-ACC-SW01"
    core1 = f"{site_cfg['prefix']}-CORE-SW01"
    core2 = f"{site_cfg['prefix']}-CORE-SW02"
    trunk_vlans = ",".join(str(v) for v in site_cfg["acc_vlans"])
    snoop_vlans = ",".join(str(v) for v in site_cfg["snoop_vlans"])

    if site_cfg["prefix"] == "HCMC":
        access_ports = """interface GigabitEthernet0/3
 description Corporate User + IP Phone Port (VLAN 40 / Voice 50)
 switchport mode access
 switchport access vlan 40
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet1/0
 description Executive/Finance + IP Phone Port (VLAN 10 / Voice 50)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet1/1
 description IoT Camera/Sensor Port (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet1/2
 description Guest Wireless AP Port (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface range GigabitEthernet0/0, GigabitEthernet1/3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!"""
        p4_portsec = """! Voice + Data ports allow up to 3 MACs (Phone Voice + Phone Data + Workstation)
interface range GigabitEthernet0/3, GigabitEthernet1/0
 switchport mode access
 switchport port-security
 switchport port-security maximum 3
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!
! Wired IoT Sensor port allows max 2 MACs (Gi1/2 Guest AP left unlocked for multi-client Wi-Fi)
interface GigabitEthernet1/1
 switchport mode access
 switchport port-security
 switchport port-security maximum 2
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!"""
    elif site_cfg["prefix"] == "HANOI":
        access_ports = """interface GigabitEthernet0/3
 description R&D Engineer Workstation + IP Phone (VLAN 20 / Voice 50)
 switchport mode access
 switchport access vlan 20
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet1/0
 description IoT Engineering Testbed (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet1/1
 description Guest Wireless AP Port (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface range GigabitEthernet0/0, GigabitEthernet1/2 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!"""
        p4_portsec = """interface GigabitEthernet0/3
 switchport mode access
 switchport port-security
 switchport port-security maximum 3
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!
interface GigabitEthernet1/0
 switchport mode access
 switchport port-security
 switchport port-security maximum 2
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!"""
    else:  # DANANG
        access_ports = """interface GigabitEthernet0/3
 description Logistics Office Staff + IP Phone (VLAN 30 / Voice 50)
 switchport mode access
 switchport access vlan 30
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet1/0
 description Warehouse Smart Camera / AGV Gateway (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet1/1
 description Automated Forklift / RFID Reader (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet1/2
 description Warehouse Guest AP (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface range GigabitEthernet0/0, GigabitEthernet1/3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated to Blackhole VLAN
 switchport mode access
 switchport access vlan 999
 shutdown
!"""
        p4_portsec = """interface GigabitEthernet0/3
 switchport mode access
 switchport port-security
 switchport port-security maximum 3
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!
interface range GigabitEthernet1/0 - 1
 switchport mode access
 switchport port-security
 switchport port-security maximum 2
 switchport port-security violation restrict
 switchport port-security mac-address sticky
 spanning-tree portfast
 spanning-tree bpduguard enable
!"""

    base_cfg = f"""{render_common_header(hostname, is_l3=False)}
{render_vlan_db()}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
!
ip dhcp snooping
ip dhcp snooping vlan {snoop_vlans}
no ip dhcp snooping information option
!
interface GigabitEthernet0/1
 description Uplink Trunk to {core1} Gi0/3
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_vlans}
 spanning-tree bpduguard disable
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/2
 description Uplink Trunk to {core2} Gi0/3
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan {trunk_vlans}
 spanning-tree bpduguard disable
 ip dhcp snooping trust
 no shutdown
!
{access_ports}
interface Vlan99
 description Management SVI
 ip address {site_cfg['acc_mgmt_ip']} 255.255.255.0
 no shutdown
!
ip default-gateway {site_cfg['mgmt_vip']}
!
"""

    p4_cfg = f"""! ==============================================================================
! {hostname} — Phase 4 Add-On: Layer 2 Hardening (Snooping / DAI / PortSec)
! Site: {site_cfg['site_label']}
! NOTE: Append to existing Phase 2 configuration (uses valid vIOS-L2 4x4 ports)
! ==============================================================================
!
ip dhcp snooping
ip dhcp snooping vlan {snoop_vlans}
no ip dhcp snooping information option
!
interface range GigabitEthernet0/1 - 2
 ip dhcp snooping trust
!
ip arp inspection vlan {snoop_vlans}
interface range GigabitEthernet0/1 - 2
 ip arp inspection trust
!
{p4_portsec}
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny   any
!
line vty 0 4
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
line vty 5 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""
    return base_cfg, p4_cfg


def build_dc_configs():
    spine = f"""{render_common_header("HCMC-DC-SPINE01", is_l3=True)}
!
interface Loopback0
 description OSPFv2/OSPFv3 Router-ID & Management Anchor
 ip address 10.254.10.4 255.255.255.255
 ipv6 address 2001:db8:fffe::14/128
 ip ospf 1 area 0
 ipv6 ospf 1 area 0
 no shutdown
!
interface GigabitEthernet0/0
 description To HCMC-DC-LEAF01 Gi0/0 | OSPF Transit 10.255.12.0/30
 no switchport
 ip address 10.255.12.1 255.255.255.252
 ipv6 address 2001:db8:ffff:120::0/127
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/1
 description To HCMC-CORE-SW01 Gi1/0 | OSPF Transit 10.255.11.0/30
 no switchport
 ip address 10.255.11.2 255.255.255.252
 ipv6 address 2001:db8:ffff:110::1/127
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/2
 description To HCMC-CORE-SW02 Gi1/0 | OSPF Transit 10.255.11.4/30
 no switchport
 ip address 10.255.11.6 255.255.255.252
 ipv6 address 2001:db8:ffff:110::3/127
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
vlan 999
 name BLACKHOLE
!
interface range GigabitEthernet0/3, GigabitEthernet1/0 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated
 switchport mode access
 switchport access vlan 999
 shutdown
!
router ospf 1
 router-id 10.254.10.4
 passive-interface default
 no passive-interface GigabitEthernet0/0
 no passive-interface GigabitEthernet0/1
 no passive-interface GigabitEthernet0/2
 network 10.254.10.4 0.0.0.0 area 0
 network 10.255.11.0 0.0.0.3 area 0
 network 10.255.11.4 0.0.0.3 area 0
 network 10.255.12.0 0.0.0.3 area 0
!
ipv6 router ospf 1
 router-id 10.254.10.4
 passive-interface default
 no passive-interface GigabitEthernet0/0
 no passive-interface GigabitEthernet0/1
 no passive-interface GigabitEthernet0/2
!
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny any
!
line vty 0 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""

    leaf = f"""{render_common_header("HCMC-DC-LEAF01", is_l3=True)}
! NOTE: EVPN-VXLAN overlay (NVE / BGP EVPN) is documented in Target Architecture;
!       Cisco vIOS-L2 emulates the L3 Spine-Leaf IPv4/IPv6 underlay here.
!
interface Loopback0
 description OSPFv2/OSPFv3 Router-ID & Compute Anchor
 ip address 10.254.10.5 255.255.255.255
 ipv6 address 2001:db8:fffe::15/128
 ip ospf 1 area 0
 ipv6 ospf 1 area 0
 no shutdown
!
interface GigabitEthernet0/0
 description To HCMC-DC-SPINE01 Gi0/0 | OSPF Transit 10.255.12.0/30
 no switchport
 ip address 10.255.12.2 255.255.255.252
 ipv6 address 2001:db8:ffff:120::1/127
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
vlan 999
 name BLACKHOLE
!
interface range GigabitEthernet0/1 - 3, GigabitEthernet1/0 - 3, GigabitEthernet2/0 - 3, GigabitEthernet3/0 - 3
 description Unused Ports - Isolated
 switchport mode access
 switchport access vlan 999
 shutdown
!
router ospf 1
 router-id 10.254.10.5
 passive-interface default
 no passive-interface GigabitEthernet0/0
 network 10.254.10.5 0.0.0.0 area 0
 network 10.255.12.0 0.0.0.3 area 0
!
ipv6 router ospf 1
 router-id 10.254.10.5
 passive-interface default
 no passive-interface GigabitEthernet0/0
!
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny any
!
line vty 0 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""
    return spine, leaf


def build_edge_router_configs(site_cfg):
    hostname = f"{site_cfg['prefix']}-EDGE-RTR01"
    core1 = f"{site_cfg['prefix']}-CORE-SW01"
    core2 = f"{site_cfg['prefix']}-CORE-SW02"

    tunnels_block = []
    bgp_overlay_defs = []
    bgp_v4_act = []
    bgp_v6_act = []

    for t in site_cfg["tunnels"]:
        tunnels_block.append(f"""interface Tunnel{t['id']}
 description {t['desc']}
 ip address {t['local_v4']} 255.255.255.252
 ipv6 address {t['local_v6']}/127
 ipv6 enable
 ip mtu 1400
 ipv6 mtu 1400
 ip tcp adjust-mss 1360
 ipv6 tcp adjust-mss 1340
 qos pre-classify
 tunnel source {t['src']}
 tunnel destination {t['dst']}
 tunnel mode gre ip
 tunnel protection ipsec profile TVI-IPSEC-PROF
 no shutdown
!""")
        rm_in = "RM-OVERLAY-PRI-IN" if t["tier"] == "primary" else "RM-OVERLAY-BKP-IN"
        bgp_overlay_defs.append(f""" neighbor {t['peer_v4']} remote-as {t['peer_asn']}
 neighbor {t['peer_v4']} description {t['desc']} (IPv4)
 neighbor {t['peer_v4']} update-source Tunnel{t['id']}
 neighbor {t['peer_v4']} soft-reconfiguration inbound
 neighbor {t['peer_v6']} remote-as {t['peer_asn']}
 neighbor {t['peer_v6']} description {t['desc']} (IPv6)
 neighbor {t['peer_v6']} update-source Tunnel{t['id']}""")
        bgp_v4_act.append(f"""  neighbor {t['peer_v4']} activate
  neighbor {t['peer_v4']} prefix-list {t['pl_in_v4']} in
  neighbor {t['peer_v4']} route-map {rm_in} in
  neighbor {t['peer_v4']} route-map {site_cfg['rm_overlay_out']} out""")
        bgp_v6_act.append(f"""  neighbor {t['peer_v6']} activate
  neighbor {t['peer_v6']} prefix-list {t['pl_in_v6']} in
  neighbor {t['peer_v6']} route-map {rm_in} in
  neighbor {t['peer_v6']} prefix-list {site_cfg['plv6_out']} out""")

    base_edge = f"""! ============================================================
! {hostname} — Phase 3: Routing, Dual-ISP WAN & Dual-Cloud GRE/IPsec Overlay
! Site    : {site_cfg['site_label']} | ASN: {site_cfg['asn']}
! ============================================================
{render_common_header(hostname, is_l3=True)}
!
interface Loopback0
 description Router-ID OSPFv2/OSPFv3 & Management Anchor
 ip address {site_cfg['lo_edge']} 255.255.255.255
 ipv6 address {site_cfg['lov6_edge']}/128
 ip ospf 1 area 0
 ipv6 ospf 1 area 0
 no shutdown
!
interface GigabitEthernet0/0
 description To {core1} Gi0/0 ({site_cfg['edge_p2p_1_net']}/30)
 ip address {site_cfg['edge_p2p_1_rtr']} 255.255.255.252
 ipv6 address {site_cfg['edge_v6_1_rtr']}
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/3
 description To {core2} Gi0/0 ({site_cfg['edge_p2p_2_net']}/30)
 ip address {site_cfg['edge_p2p_2_rtr']} 255.255.255.252
 ipv6 address {site_cfg['edge_v6_2_rtr']}
 ipv6 enable
 ip ospf 1 area 0
 ip ospf network point-to-point
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/1
 description ISP-A Primary WAN Uplink ({site_cfg['ispa_net']}/30)
 ip address {site_cfg['ispa_local']} 255.255.255.252
 ipv6 address {site_cfg['ispa_v6_local']}/127
 no shutdown
!
interface GigabitEthernet0/2
 description ISP-B Backup WAN Uplink ({site_cfg['ispb_net']}/30)
 ip address {site_cfg['ispb_local']} 255.255.255.252
 ipv6 address {site_cfg['ispb_v6_local']}/127
 no shutdown
!
router ospf 1
 router-id {site_cfg['lo_edge']}
 default-information originate
 passive-interface default
 no passive-interface GigabitEthernet0/0
 no passive-interface GigabitEthernet0/3
 network {site_cfg['lo_edge']} 0.0.0.0 area 0
 network {site_cfg['edge_p2p_1_net']} 0.0.0.3 area 0
 network {site_cfg['edge_p2p_2_net']} 0.0.0.3 area 0
!
ipv6 router ospf 1
 router-id {site_cfg['lo_edge']}
 default-information originate
 passive-interface default
 no passive-interface GigabitEthernet0/0
 no passive-interface GigabitEthernet0/3
!
crypto ikev2 proposal TVI-IKEv2-PROP
 encryption aes-cbc-256
 integrity sha256
 group 14
!
crypto ikev2 policy TVI-IKEv2-POL
 match fvrf any
 proposal TVI-IKEv2-PROP
!
crypto ikev2 keyring TVI-IKEv2-KR
 peer ANY
  address 0.0.0.0 0.0.0.0
  pre-shared-key <PSK_REPLACE_WITH_ENV_VAR>
!
crypto ikev2 profile TVI-IKEv2-PROF
 match identity remote any
 authentication local pre-share
 authentication remote pre-share
 keyring local TVI-IKEv2-KR
!
crypto ipsec transform-set TVI-TS esp-aes 256 esp-sha256-hmac
 mode tunnel
!
crypto ipsec profile TVI-IPSEC-PROF
 set transform-set TVI-TS
 set ikev2-profile TVI-IKEv2-PROF
 qos pre-classify
!
{chr(10).join(tunnels_block)}
!
ip prefix-list {site_cfg['pl_isp_out']} seq 10 permit {site_cfg['site_agg']}
ip prefix-list {site_cfg['pl_isp_out']} seq 20 deny 0.0.0.0/0 le 32
!
ip prefix-list PL-DEFAULT-ONLY seq 10 permit 0.0.0.0/0
ip prefix-list PL-DEFAULT-ONLY seq 15 permit 8.8.8.8/32
ip prefix-list PL-DEFAULT-ONLY seq 16 permit 1.1.1.1/32
ip prefix-list PL-DEFAULT-ONLY seq 20 deny 0.0.0.0/0 le 32
!
ip prefix-list PL-OVERLAY-OUT seq 10 permit {site_cfg['site_agg']}
ip prefix-list PL-OVERLAY-OUT seq 15 permit {site_cfg['lo_agg']}
{site_cfg['pl_overlay_in_defs']}
!
ipv6 prefix-list PLV6-DEFAULT seq 10 permit ::/0
ipv6 prefix-list PLV6-DEFAULT seq 15 permit 2001:4860:4860::8888/128
ipv6 prefix-list PLV6-DEFAULT seq 16 permit 2606:4700:4700::1111/128
ipv6 prefix-list {site_cfg['plv6_out']} seq 10 permit {site_cfg['site_v6_agg']}
{site_cfg['plv6_in_defs']}
!
route-map RM-ISP-A-IN permit 10
 description Set ISP-A as primary Internet path via local-preference 150
 set local-preference 150
!
route-map RM-ISP-B-IN permit 10
 description Set ISP-B as backup Internet path via local-preference 100
 set local-preference 100
!
route-map RM-OVERLAY-PRI-IN permit 10
 description Prefer Primary ISP-A Overlay Tunnel (local-pref 200)
 set local-preference 200
!
route-map RM-OVERLAY-BKP-IN permit 10
 description Secondary ISP-B Overlay Tunnel (local-pref 120)
 set local-preference 120
!
route-map RM-ISP-OUT permit 10
 description Advertise site aggregate to simulated ISPs
 match ip address prefix-list {site_cfg['pl_isp_out']}
!
route-map {site_cfg['rm_overlay_out']} permit 10
 match ip address prefix-list PL-OVERLAY-OUT
!
router bgp {site_cfg['asn']}
 bgp router-id {site_cfg['lo_edge']}
 bgp log-neighbor-changes
 no bgp default ipv4-unicast
 !
 neighbor {site_cfg['ispa_peer']} remote-as 65101
 neighbor {site_cfg['ispa_peer']} description ISP-A eBGP Primary (AS 65101)
 neighbor {site_cfg['ispa_peer']} soft-reconfiguration inbound
 neighbor {site_cfg['ispa_v6_peer']} remote-as 65101
 neighbor {site_cfg['ispa_v6_peer']} description ISP-A IPv6 eBGP Primary
 !
 neighbor {site_cfg['ispb_peer']} remote-as 65102
 neighbor {site_cfg['ispb_peer']} description ISP-B eBGP Backup (AS 65102)
 neighbor {site_cfg['ispb_peer']} soft-reconfiguration inbound
 neighbor {site_cfg['ispb_v6_peer']} remote-as 65102
 neighbor {site_cfg['ispb_v6_peer']} description ISP-B IPv6 eBGP Backup
 !
{chr(10).join(bgp_overlay_defs)}
 !
 address-family ipv4
  network {site_cfg['site_net']} mask 255.255.0.0
  network {site_cfg['lo_net']} mask 255.255.255.0
  aggregate-address {site_cfg['site_net']} 255.255.0.0 summary-only
  neighbor {site_cfg['ispa_peer']} activate
  neighbor {site_cfg['ispa_peer']} prefix-list PL-DEFAULT-ONLY in
  neighbor {site_cfg['ispa_peer']} route-map RM-ISP-A-IN in
  neighbor {site_cfg['ispa_peer']} route-map RM-ISP-OUT out
  neighbor {site_cfg['ispb_peer']} activate
  neighbor {site_cfg['ispb_peer']} prefix-list PL-DEFAULT-ONLY in
  neighbor {site_cfg['ispb_peer']} route-map RM-ISP-B-IN in
  neighbor {site_cfg['ispb_peer']} route-map RM-ISP-OUT out
{chr(10).join(bgp_v4_act)}
 exit-address-family
 !
 address-family ipv6 unicast
  network {site_cfg['site_v6_agg']}
  neighbor {site_cfg['ispa_v6_peer']} activate
  neighbor {site_cfg['ispa_v6_peer']} prefix-list PLV6-DEFAULT in
  neighbor {site_cfg['ispa_v6_peer']} route-map RM-ISP-A-IN in
  neighbor {site_cfg['ispa_v6_peer']} prefix-list {site_cfg['plv6_out']} out
  neighbor {site_cfg['ispb_v6_peer']} activate
  neighbor {site_cfg['ispb_v6_peer']} prefix-list PLV6-DEFAULT in
  neighbor {site_cfg['ispb_v6_peer']} route-map RM-ISP-B-IN in
  neighbor {site_cfg['ispb_v6_peer']} prefix-list {site_cfg['plv6_out']} out
{chr(10).join(bgp_v6_act)}
 exit-address-family
!
ip route {site_cfg['site_net']} 255.255.0.0 Null0
ip route {site_cfg['lo_net']} 255.255.255.0 Null0
ipv6 route {site_cfg['site_v6_agg']} Null0
!
"""

    nat_permits = "\n".join(f" permit ip {p} any" for p in site_cfg["nat_permits"])
    p4_edge = f"""! ==============================================================================
! {hostname} — Phase 4 Add-On: Security ACLs, NAT/PAT & QoS
! Site: {site_cfg['site_label']} | ASN: {site_cfg['asn']}
! NOTE: Append to existing Phase 3 configuration
! ==============================================================================
!
interface GigabitEthernet0/0
 description To {core1} Gi0/0 | OSPF Transit | NAT Inside
 ip nat inside
!
interface GigabitEthernet0/3
 description To {core2} Gi0/0 | OSPF Transit | NAT Inside
 ip nat inside
!
interface GigabitEthernet0/1
 description To ISP-A-RTR01 | Primary WAN | NAT Outside
 ip nat outside
!
interface GigabitEthernet0/2
 description To ISP-B-RTR01 | Backup WAN | NAT Outside
 ip nat outside
!
! Exempt all inter-site RFC1918 traffic (10.0.0.0/8) from NAT; permit authorized VLANs; block IoT & Mgmt
ip access-list extended ACL-NAT-PERMIT
 deny   ip {site_cfg['site_net']} 0.0.255.255 10.0.0.0 0.255.255.255
{nat_permits}
 deny   ip any any
!
route-map RM-NAT-ISP-A permit 10
 match ip address ACL-NAT-PERMIT
 match interface GigabitEthernet0/1
!
route-map RM-NAT-ISP-B permit 10
 match ip address ACL-NAT-PERMIT
 match interface GigabitEthernet0/2
!
ip nat inside source route-map RM-NAT-ISP-A interface GigabitEthernet0/1 overload
ip nat inside source route-map RM-NAT-ISP-B interface GigabitEthernet0/2 overload
!
no ip http server
no ip http secure-server
snmp-server group TVI-SNMP-GRP v3 priv access ACL-MGMT-PROTECT
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny   any
!
line vty 0 4
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
line vty 5 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
ip access-list extended ACL-QOS-VOICE
 permit udp 10.0.0.0 0.255.255.255 any range 16384 32767
 permit udp any 10.0.0.0 0.255.255.255 range 16384 32767
 permit ip {site_cfg['voice_wc']} any
!
ip access-list extended ACL-QOS-SIGNAL
 permit tcp any any eq 5060
 permit udp any any eq 5060
 permit tcp any any eq 5061
!
ip access-list extended ACL-QOS-VIDEO
 permit udp any any range 50000 50050
!
class-map match-any CM-VOICE
 match dscp ef
 match access-group name ACL-QOS-VOICE
!
class-map match-any CM-SIGNAL
 match dscp cs3
 match access-group name ACL-QOS-SIGNAL
!
class-map match-any CM-VIDEO
 match dscp af31
 match access-group name ACL-QOS-VIDEO
!
policy-map PM-WAN-EDGE-QOS
 class CM-VOICE
  set dscp ef
  priority percent 20
 !
 class CM-SIGNAL
  set dscp cs3
  bandwidth percent 5
 !
 class CM-VIDEO
  set dscp af31
  bandwidth percent 30
 !
 class class-default
  fair-queue
!
interface GigabitEthernet0/1
 service-policy output PM-WAN-EDGE-QOS
!
interface GigabitEthernet0/2
 service-policy output PM-WAN-EDGE-QOS
!
end
"""

    ipsla_cfg = f"""! ==============================================================================
! {hostname} — Advanced Feature: IP SLA & Object Tracking with EEM Failover
! Site: {site_cfg['site_label']} | ASN: {site_cfg['asn']}
! ==============================================================================
!
ip sla 1
 icmp-echo {site_cfg['ispa_peer']} source-interface GigabitEthernet0/1
 threshold 1000
 timeout 1000
 frequency 3
exit
ip sla schedule 1 life forever start-time now
!
track 1 ip sla 1 reachability
 delay down 6 up 9
!
event manager applet EEM-ISPA-FAIL
 event track 1 state down
 action 1.0 syslog msg "%TVI-WAN-ALERT: ISP-A probe FAILED! Dynamic failover to ISP-B in progress."
 action 2.0 cli command "enable"
 action 2.1 cli command "configure terminal"
 action 2.2 cli command "route-map RM-ISP-A-IN permit 10"
 action 2.3 cli command "set local-preference 50"
 action 2.4 cli command "end"
 action 3.0 cli command "clear ip bgp {site_cfg['ispa_peer']} soft in"
 action 4.0 syslog msg "%TVI-WAN-ALERT: BGP failover to ISP-B completed."
!
event manager applet EEM-ISPA-RESTORE
 event track 1 state up
 action 1.0 syslog msg "%TVI-WAN-ALERT: ISP-A probe RECOVERED! Preempting back to ISP-A."
 action 2.0 cli command "enable"
 action 2.1 cli command "configure terminal"
 action 2.2 cli command "route-map RM-ISP-A-IN permit 10"
 action 2.3 cli command "set local-preference 150"
 action 2.4 cli command "end"
 action 3.0 cli command "clear ip bgp {site_cfg['ispa_peer']} soft in"
 action 4.0 syslog msg "%TVI-WAN-ALERT: Primary ISP-A restored successfully."
!
end
"""
    return base_edge, p4_edge, ipsla_cfg


def build_isp_configs():
    ispa = f"""{render_common_header("ISP-A-RTR01", is_l3=True)}
!
interface Loopback0
 description ISP-A Router-ID
 ip address 10.254.101.1 255.255.255.255
 ipv6 address 2001:db8:fffe::101/128
 no shutdown
!
interface Loopback8
 description Simulated Public Internet Anycast Target (DNS / Ping Test)
 ip address 8.8.8.8 255.255.255.255
 ipv6 address 2001:4860:4860::8888/128
 no shutdown
!
interface GigabitEthernet0/0
 description Inter-ISP IXP Peering to ISP-B-RTR01 Gi0/0 (AS 65102)
 ip address 10.255.100.1 255.255.255.252
 ipv6 address 2001:db8:ffff:100::0/127
 no shutdown
!
interface GigabitEthernet0/1
 description Customer Uplink: HCMC-EDGE-RTR01 Gi0/1 (AS 65010)
 ip address 10.255.1.2 255.255.255.252
 ipv6 address 2001:db8:ffff:1::1/127
 no shutdown
!
interface GigabitEthernet0/2
 description Customer Uplink: HANOI-EDGE-RTR01 Gi0/1 (AS 65020)
 ip address 10.255.2.2 255.255.255.252
 ipv6 address 2001:db8:ffff:2::1/127
 no shutdown
!
interface GigabitEthernet0/3
 description Customer Uplink: DANANG-EDGE-RTR01 Gi0/1 (AS 65030)
 ip address 10.255.3.2 255.255.255.252
 ipv6 address 2001:db8:ffff:3::1/127
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 Null0
ipv6 route ::/0 Null0
!
router bgp 65101
 bgp router-id 10.254.101.1
 bgp log-neighbor-changes
 no bgp default ipv4-unicast
 !
 neighbor 10.255.100.2 remote-as 65102
 neighbor 10.255.100.2 description ISP-B IXP Peer
 neighbor 2001:db8:ffff:100::1 remote-as 65102
 !
 neighbor 10.255.1.1 remote-as 65010
 neighbor 10.255.1.1 description HCMC-EDGE-RTR01
 neighbor 2001:db8:ffff:1::0 remote-as 65010
 !
 neighbor 10.255.2.1 remote-as 65020
 neighbor 10.255.2.1 description HANOI-EDGE-RTR01
 neighbor 2001:db8:ffff:2::0 remote-as 65020
 !
 neighbor 10.255.3.1 remote-as 65030
 neighbor 10.255.3.1 description DANANG-EDGE-RTR01
 neighbor 2001:db8:ffff:3::0 remote-as 65030
 !
 address-family ipv4 unicast
  network 0.0.0.0
  network 8.8.8.8 mask 255.255.255.255
  network 10.255.1.0 mask 255.255.255.252
  network 10.255.2.0 mask 255.255.255.252
  network 10.255.3.0 mask 255.255.255.252
  neighbor 10.255.100.2 activate
  neighbor 10.255.1.1 activate
  neighbor 10.255.1.1 default-originate
  neighbor 10.255.2.1 activate
  neighbor 10.255.2.1 default-originate
  neighbor 10.255.3.1 activate
  neighbor 10.255.3.1 default-originate
 exit-address-family
 !
 address-family ipv6 unicast
  network 2001:4860:4860::8888/128
  neighbor 2001:db8:ffff:100::1 activate
  neighbor 2001:db8:ffff:1::0 activate
  neighbor 2001:db8:ffff:1::0 default-originate
  neighbor 2001:db8:ffff:2::0 activate
  neighbor 2001:db8:ffff:2::0 default-originate
  neighbor 2001:db8:ffff:3::0 activate
  neighbor 2001:db8:ffff:3::0 default-originate
 exit-address-family
!
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 permit 10.255.0.0 0.0.255.255
 deny any
!
line vty 0 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""

    ispb = f"""{render_common_header("ISP-B-RTR01", is_l3=True)}
!
interface Loopback0
 description ISP-B Router-ID
 ip address 10.254.102.1 255.255.255.255
 ipv6 address 2001:db8:fffe::102/128
 no shutdown
!
interface Loopback8
 description Simulated Public Internet Secondary Target (1.1.1.1)
 ip address 1.1.1.1 255.255.255.255
 ipv6 address 2606:4700:4700::1111/128
 no shutdown
!
interface GigabitEthernet0/0
 description Inter-ISP IXP Peering to ISP-A-RTR01 Gi0/0 (AS 65101)
 ip address 10.255.100.2 255.255.255.252
 ipv6 address 2001:db8:ffff:100::1/127
 no shutdown
!
interface GigabitEthernet0/1
 description Customer Uplink: HCMC-EDGE-RTR01 Gi0/2 (AS 65010)
 ip address 10.255.1.6 255.255.255.252
 ipv6 address 2001:db8:ffff:11::1/127
 no shutdown
!
interface GigabitEthernet0/2
 description Customer Uplink: HANOI-EDGE-RTR01 Gi0/2 (AS 65020)
 ip address 10.255.2.6 255.255.255.252
 ipv6 address 2001:db8:ffff:12::1/127
 no shutdown
!
interface GigabitEthernet0/3
 description Customer Uplink: DANANG-EDGE-RTR01 Gi0/2 (AS 65030)
 ip address 10.255.3.6 255.255.255.252
 ipv6 address 2001:db8:ffff:13::1/127
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 Null0
ipv6 route ::/0 Null0
!
router bgp 65102
 bgp router-id 10.254.102.1
 bgp log-neighbor-changes
 no bgp default ipv4-unicast
 !
 neighbor 10.255.100.1 remote-as 65101
 neighbor 10.255.100.1 description ISP-A IXP Peer
 neighbor 2001:db8:ffff:100::0 remote-as 65101
 !
 neighbor 10.255.1.5 remote-as 65010
 neighbor 10.255.1.5 description HCMC-EDGE-RTR01
 neighbor 2001:db8:ffff:11::0 remote-as 65010
 !
 neighbor 10.255.2.5 remote-as 65020
 neighbor 10.255.2.5 description HANOI-EDGE-RTR01
 neighbor 2001:db8:ffff:12::0 remote-as 65020
 !
 neighbor 10.255.3.5 remote-as 65030
 neighbor 10.255.3.5 description DANANG-EDGE-RTR01
 neighbor 2001:db8:ffff:13::0 remote-as 65030
 !
 address-family ipv4 unicast
  network 0.0.0.0
  network 1.1.1.1 mask 255.255.255.255
  network 10.255.1.4 mask 255.255.255.252
  network 10.255.2.4 mask 255.255.255.252
  network 10.255.3.4 mask 255.255.255.252
  neighbor 10.255.100.1 activate
  neighbor 10.255.1.5 activate
  neighbor 10.255.1.5 default-originate
  neighbor 10.255.2.5 activate
  neighbor 10.255.2.5 default-originate
  neighbor 10.255.3.5 activate
  neighbor 10.255.3.5 default-originate
 exit-address-family
 !
 address-family ipv6 unicast
  network 2606:4700:4700::1111/128
  neighbor 2001:db8:ffff:100::0 activate
  neighbor 2001:db8:ffff:11::0 activate
  neighbor 2001:db8:ffff:11::0 default-originate
  neighbor 2001:db8:ffff:12::0 activate
  neighbor 2001:db8:ffff:12::0 default-originate
  neighbor 2001:db8:ffff:13::0 activate
  neighbor 2001:db8:ffff:13::0 default-originate
 exit-address-family
!
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 permit 10.255.0.0 0.0.255.255
 deny any
!
line vty 0 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""
    return ispa, ispb


def build_central_services_config():
    return f"""{render_common_header("HQ-SERVICES-SRV01", is_l3=True)}
! ==============================================================================
! CENTRALIZED DHCP, DNS & NTP INFRASTRUCTURE SERVER (HQ VLAN 80)
! Primary DHCP IP : 10.10.32.10/22 | Secondary DNS/NTP IP : 10.10.32.11/22
! Connected Port  : HQ-SERVICES-SRV01 Gi0/0 <-> HCMC-CORE-SW01 Gi1/1 (VLAN 80)
! ==============================================================================
!
interface GigabitEthernet0/0
 description Uplink to HCMC-CORE-SW01 Gi1/1 (VLAN 80 SERVER_DC)
 ip address 10.10.32.11 255.255.252.0 secondary
 ip address 10.10.32.10 255.255.252.0
 ipv6 address 2001:db8:10:80::10/64
 ipv6 address 2001:db8:10:80::11/64
 no shutdown
!
! Default gateway to HCMC Core HSRP VIP (.1) — mandatory for DHCP Relay returns to Hanoi/Da Nang!
ip route 0.0.0.0 0.0.0.0 10.10.32.1
ipv6 route ::/0 2001:db8:10:80::1
!
! Authoritative Internal DNS & Stratum-3 NTP Service
ip dns server
ip host hq-services.tvi.internal 10.10.32.10 2001:db8:10:80::10
ip host ns1.tvi.internal 10.10.32.11 2001:db8:10:80::11
ip host ai-cluster.tvi.internal 10.20.32.10 2001:db8:20:80::10
ip host wms.tvi.internal 10.30.80.10 2001:db8:30:80::10
ntp master 3
!
! --- EXCLUDED ADDRESSES (HSRP Gateways & Static Infrastructure) ---
ip dhcp excluded-address 10.10.0.1 10.10.0.99
ip dhcp excluded-address 10.10.48.1 10.10.48.99
ip dhcp excluded-address 10.10.32.1 10.10.32.99
ip dhcp excluded-address 10.10.36.1 10.10.36.99
ip dhcp excluded-address 10.10.40.1 10.10.40.99
ip dhcp excluded-address 10.10.42.1 10.10.42.99
ip dhcp excluded-address 10.10.44.1 10.10.44.254
!
ip dhcp excluded-address 10.20.0.1 10.20.0.99
ip dhcp excluded-address 10.20.32.1 10.20.32.99
ip dhcp excluded-address 10.20.36.1 10.20.36.99
ip dhcp excluded-address 10.20.40.1 10.20.40.99
ip dhcp excluded-address 10.20.42.1 10.20.42.99
ip dhcp excluded-address 10.20.44.1 10.20.44.254
!
ip dhcp excluded-address 10.30.0.1 10.30.0.99
ip dhcp excluded-address 10.30.64.1 10.30.64.99
ip dhcp excluded-address 10.30.80.1 10.30.80.99
ip dhcp excluded-address 10.30.84.1 10.30.84.99
ip dhcp excluded-address 10.30.86.1 10.30.86.99
ip dhcp excluded-address 10.30.88.1 10.30.88.254
!
! --- DHCP POOLS: HCMC HQ ---
ip dhcp pool HCMC_CORP_USERS
 network 10.10.0.0 255.255.224.0
 default-router 10.10.0.1
 dns-server 10.10.32.11
 domain-name tvi.internal
 lease 3
!
ip dhcp pool HCMC_EXEC_FINANCE
 network 10.10.48.0 255.255.255.0
 default-router 10.10.48.1
 dns-server 10.10.32.11
 domain-name tvi.internal
 lease 7
!
ip dhcp pool HCMC_VOICE
 network 10.10.40.0 255.255.254.0
 default-router 10.10.40.1
 dns-server 10.10.32.11
 option 150 ip 10.10.32.10
 lease 30
!
ip dhcp pool HCMC_GUEST
 network 10.10.42.0 255.255.254.0
 default-router 10.10.42.1
 dns-server 8.8.8.8 1.1.1.1
 lease 0 4
!
ip dhcp pool HCMC_IOT
 network 10.10.36.0 255.255.252.0
 default-router 10.10.36.1
 dns-server 10.10.32.11
 lease 30
!
! --- DHCP POOLS: HANOI R&D ---
ip dhcp pool HANOI_RND_ENGINEERING
 network 10.20.0.0 255.255.224.0
 default-router 10.20.0.1
 dns-server 10.10.32.11
 domain-name tvi.internal
 lease 3
!
ip dhcp pool HANOI_VOICE
 network 10.20.40.0 255.255.254.0
 default-router 10.20.40.1
 dns-server 10.10.32.11
 option 150 ip 10.10.32.10
 lease 30
!
ip dhcp pool HANOI_GUEST
 network 10.20.42.0 255.255.254.0
 default-router 10.20.42.1
 dns-server 8.8.8.8 1.1.1.1
 lease 0 4
!
ip dhcp pool HANOI_IOT
 network 10.20.36.0 255.255.252.0
 default-router 10.20.36.1
 dns-server 10.10.32.11
 lease 30
!
! --- DHCP POOLS: DA NANG LOGISTICS ---
ip dhcp pool DANANG_IOT_WAREHOUSE
 network 10.30.0.0 255.255.192.0
 default-router 10.30.0.1
 dns-server 10.10.32.11
 domain-name tvi.internal
 lease 30
!
ip dhcp pool DANANG_LOGISTICS_OPS
 network 10.30.64.0 255.255.240.0
 default-router 10.30.64.1
 dns-server 10.10.32.11
 domain-name tvi.internal
 lease 7
!
ip dhcp pool DANANG_VOICE
 network 10.30.84.0 255.255.254.0
 default-router 10.30.84.1
 dns-server 10.10.32.11
 option 150 ip 10.10.32.10
 lease 30
!
ip dhcp pool DANANG_GUEST
 network 10.30.86.0 255.255.254.0
 default-router 10.30.86.1
 dns-server 8.8.8.8 1.1.1.1
 lease 0 4
!
no ip http server
no ip http secure-server
!
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 permit 10.254.0.0 0.0.255.255
 deny any
!
line vty 0 15
 access-class ACL-MGMT-PROTECT in
 login local
 transport input ssh
 exec-timeout 10 0
!
end
"""


SITES = {
    "HCMC": {
        "prefix": "HCMC",
        "site_label": "HQ Ho Chi Minh City",
        "asn": 65010,
        "lo_edge": "10.254.10.1",
        "lov6_edge": "2001:db8:fffe::10",
        "lo_sw1": "10.254.10.2",
        "lov6_sw1": "2001:db8:fffe::11",
        "lo_sw2": "10.254.10.3",
        "lov6_sw2": "2001:db8:fffe::12",
        "lo_net": "10.254.10.0",
        "lo_agg": "10.254.10.0/24",
        "site_net": "10.10.0.0",
        "site_agg": "10.10.0.0/16",
        "site_v6_agg": "2001:db8:10::/48",
        "edge_p2p_1_net": "10.255.10.0",
        "edge_p2p_1_sw": "10.255.10.1",
        "edge_p2p_1_rtr": "10.255.10.2",
        "edge_v6_1_sw": "2001:db8:ffff:101::0/127",
        "edge_v6_1_rtr": "2001:db8:ffff:101::1/127",
        "edge_p2p_2_net": "10.255.10.4",
        "edge_p2p_2_sw": "10.255.10.5",
        "edge_p2p_2_rtr": "10.255.10.6",
        "edge_v6_2_sw": "2001:db8:ffff:102::0/127",
        "edge_v6_2_rtr": "2001:db8:ffff:102::1/127",
        "ispa_net": "10.255.1.0",
        "ispa_local": "10.255.1.1",
        "ispa_peer": "10.255.1.2",
        "ispa_v6_local": "2001:db8:ffff:1::0",
        "ispa_v6_peer": "2001:db8:ffff:1::1",
        "ispb_net": "10.255.1.4",
        "ispb_local": "10.255.1.5",
        "ispb_peer": "10.255.1.6",
        "ispb_v6_local": "2001:db8:ffff:11::0",
        "ispb_v6_peer": "2001:db8:ffff:11::1",
        "sw1_active": [10, 40, 60, 80],
        "sw2_active": [50, 70, 99],
        "po_vlans": [10, 40, 50, 60, 70, 80, 99],
        "acc_vlans": [10, 40, 50, 60, 70, 99],
        "snoop_vlans": [10, 40, 50, 60, 70],
        "mgmt_net": "10.10.44.0",
        "mgmt_vip": "10.10.44.1",
        "acc_mgmt_ip": "10.10.44.11",
        "guest_vip": "10.10.42.1",
        "iot_vip": "10.10.36.1",
        "local_srv_net": "10.10.32.0",
        "local_srv_v6": "2001:db8:10:80::/64",
        "voice_wc": "10.10.40.0 0.0.1.255",
        "nat_permits": [
            "10.10.0.0 0.0.31.255",
            "10.10.32.0 0.0.3.255",
            "10.10.40.0 0.0.1.255",
            "10.10.42.0 0.0.1.255",
            "10.10.48.0 0.0.0.255",
        ],
        "pl_isp_out": "PL-HCMC-OUT",
        "plv6_out": "PLV6-HCMC-OUT",
        "rm_overlay_out": "RM-INTERSITE-HCMC-OUT",
        "pl_overlay_in_defs": (
            "ip prefix-list PL-OVERLAY-IN-HANOI seq 10 permit 10.20.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-HANOI seq 15 permit 10.254.20.0/24\n"
            "ip prefix-list PL-OVERLAY-IN-DANANG seq 10 permit 10.30.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-DANANG seq 15 permit 10.254.30.0/24"
        ),
        "plv6_in_defs": (
            "ipv6 prefix-list PLV6-HANOI-IN seq 10 permit 2001:db8:20::/48\n"
            "ipv6 prefix-list PLV6-DANANG-IN seq 10 permit 2001:db8:30::/48"
        ),
        "tunnels": [
            {"id": 12, "tier": "primary", "desc": "GRE-IPsec Primary HCMC-to-Hanoi (ISP-A)", "local_v4": "10.253.12.1", "peer_v4": "10.253.12.2", "local_v6": "2001:db8:fffd:12::0", "peer_v6": "2001:db8:fffd:12::1", "src": "10.255.1.1", "dst": "10.255.2.1", "peer_asn": 65020, "pl_in_v4": "PL-OVERLAY-IN-HANOI", "pl_in_v6": "PLV6-HANOI-IN"},
            {"id": 13, "tier": "primary", "desc": "GRE-IPsec Primary HCMC-to-DaNang (ISP-A)", "local_v4": "10.253.13.1", "peer_v4": "10.253.13.2", "local_v6": "2001:db8:fffd:13::0", "peer_v6": "2001:db8:fffd:13::1", "src": "10.255.1.1", "dst": "10.255.3.1", "peer_asn": 65030, "pl_in_v4": "PL-OVERLAY-IN-DANANG", "pl_in_v6": "PLV6-DANANG-IN"},
            {"id": 112, "tier": "backup", "desc": "GRE-IPsec Backup HCMC-to-Hanoi (ISP-B)", "local_v4": "10.253.112.1", "peer_v4": "10.253.112.2", "local_v6": "2001:db8:fffd:112::0", "peer_v6": "2001:db8:fffd:112::1", "src": "10.255.1.5", "dst": "10.255.2.5", "peer_asn": 65020, "pl_in_v4": "PL-OVERLAY-IN-HANOI", "pl_in_v6": "PLV6-HANOI-IN"},
            {"id": 113, "tier": "backup", "desc": "GRE-IPsec Backup HCMC-to-DaNang (ISP-B)", "local_v4": "10.253.113.1", "peer_v4": "10.253.113.2", "local_v6": "2001:db8:fffd:113::0", "peer_v6": "2001:db8:fffd:113::1", "src": "10.255.1.5", "dst": "10.255.3.5", "peer_asn": 65030, "pl_in_v4": "PL-OVERLAY-IN-DANANG", "pl_in_v6": "PLV6-DANANG-IN"},
        ],
        "svis": [
            {"vlan": 10, "desc": "Executive and Finance Gateway", "ip1": "10.10.48.2", "ip2": "10.10.48.3", "mask": "255.255.255.0", "vip": "10.10.48.1", "v6_prefix": "2001:db8:10:10", "helper": True},
            {"vlan": 40, "desc": "Corporate Users Gateway", "ip1": "10.10.0.2", "ip2": "10.10.0.3", "mask": "255.255.224.0", "vip": "10.10.0.1", "v6_prefix": "2001:db8:10:40", "helper": True},
            {"vlan": 50, "desc": "VoIP Voice Gateway", "ip1": "10.10.40.2", "ip2": "10.10.40.3", "mask": "255.255.254.0", "vip": "10.10.40.1", "v6_prefix": "2001:db8:10:50", "helper": True},
            {"vlan": 60, "desc": "Guest Wireless Gateway", "ip1": "10.10.42.2", "ip2": "10.10.42.3", "mask": "255.255.254.0", "vip": "10.10.42.1", "v6_prefix": "2001:db8:10:60", "helper": True},
            {"vlan": 70, "desc": "IoT HQ Gateway", "ip1": "10.10.36.2", "ip2": "10.10.36.3", "mask": "255.255.252.0", "vip": "10.10.36.1", "v6_prefix": "2001:db8:10:70", "helper": True},
            {"vlan": 80, "desc": "Data Center Services Gateway", "ip1": "10.10.32.2", "ip2": "10.10.32.3", "mask": "255.255.252.0", "vip": "10.10.32.1", "v6_prefix": "2001:db8:10:80", "helper": False},
            {"vlan": 99, "desc": "Network Management SVI", "ip1": "10.10.44.2", "ip2": "10.10.44.3", "mask": "255.255.255.0", "vip": "10.10.44.1", "v6_prefix": "2001:db8:10:99", "helper": False},
        ],
    },
    "HANOI": {
        "prefix": "HANOI",
        "site_label": "Branch Hanoi R&D",
        "asn": 65020,
        "lo_edge": "10.254.20.1",
        "lov6_edge": "2001:db8:fffe::20",
        "lo_sw1": "10.254.20.2",
        "lov6_sw1": "2001:db8:fffe::21",
        "lo_sw2": "10.254.20.3",
        "lov6_sw2": "2001:db8:fffe::22",
        "lo_net": "10.254.20.0",
        "lo_agg": "10.254.20.0/24",
        "site_net": "10.20.0.0",
        "site_agg": "10.20.0.0/16",
        "site_v6_agg": "2001:db8:20::/48",
        "edge_p2p_1_net": "10.255.20.0",
        "edge_p2p_1_sw": "10.255.20.1",
        "edge_p2p_1_rtr": "10.255.20.2",
        "edge_v6_1_sw": "2001:db8:ffff:201::0/127",
        "edge_v6_1_rtr": "2001:db8:ffff:201::1/127",
        "edge_p2p_2_net": "10.255.20.4",
        "edge_p2p_2_sw": "10.255.20.5",
        "edge_p2p_2_rtr": "10.255.20.6",
        "edge_v6_2_sw": "2001:db8:ffff:202::0/127",
        "edge_v6_2_rtr": "2001:db8:ffff:202::1/127",
        "ispa_net": "10.255.2.0",
        "ispa_local": "10.255.2.1",
        "ispa_peer": "10.255.2.2",
        "ispa_v6_local": "2001:db8:ffff:2::0",
        "ispa_v6_peer": "2001:db8:ffff:2::1",
        "ispb_net": "10.255.2.4",
        "ispb_local": "10.255.2.5",
        "ispb_peer": "10.255.2.6",
        "ispb_v6_local": "2001:db8:ffff:12::0",
        "ispb_v6_peer": "2001:db8:ffff:12::1",
        "sw1_active": [20, 80],
        "sw2_active": [50, 60, 70, 99],
        "po_vlans": [20, 50, 60, 70, 80, 99],
        "acc_vlans": [20, 50, 60, 70, 99],
        "snoop_vlans": [20, 50, 60, 70],
        "mgmt_net": "10.20.44.0",
        "mgmt_vip": "10.20.44.1",
        "acc_mgmt_ip": "10.20.44.11",
        "guest_vip": "10.20.42.1",
        "iot_vip": "10.20.36.1",
        "local_srv_net": "10.20.32.0",
        "local_srv_v6": "2001:db8:20:80::/64",
        "voice_wc": "10.20.40.0 0.0.1.255",
        "nat_permits": [
            "10.20.0.0 0.0.31.255",
            "10.20.32.0 0.0.3.255",
            "10.20.40.0 0.0.1.255",
            "10.20.42.0 0.0.1.255",
        ],
        "pl_isp_out": "PL-HANOI-OUT",
        "plv6_out": "PLV6-HANOI-OUT",
        "rm_overlay_out": "RM-INTERSITE-HANOI-OUT",
        "pl_overlay_in_defs": (
            "ip prefix-list PL-OVERLAY-IN-HCMC seq 10 permit 10.10.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-HCMC seq 15 permit 10.254.10.0/24\n"
            "ip prefix-list PL-OVERLAY-IN-DANANG seq 10 permit 10.30.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-DANANG seq 15 permit 10.254.30.0/24"
        ),
        "plv6_in_defs": (
            "ipv6 prefix-list PLV6-HCMC-IN seq 10 permit 2001:db8:10::/48\n"
            "ipv6 prefix-list PLV6-DANANG-IN seq 10 permit 2001:db8:30::/48"
        ),
        "tunnels": [
            {"id": 12, "tier": "primary", "desc": "GRE-IPsec Primary Hanoi-to-HCMC (ISP-A)", "local_v4": "10.253.12.2", "peer_v4": "10.253.12.1", "local_v6": "2001:db8:fffd:12::1", "peer_v6": "2001:db8:fffd:12::0", "src": "10.255.2.1", "dst": "10.255.1.1", "peer_asn": 65010, "pl_in_v4": "PL-OVERLAY-IN-HCMC", "pl_in_v6": "PLV6-HCMC-IN"},
            {"id": 23, "tier": "primary", "desc": "GRE-IPsec Primary Hanoi-to-DaNang (ISP-A)", "local_v4": "10.253.23.1", "peer_v4": "10.253.23.2", "local_v6": "2001:db8:fffd:23::0", "peer_v6": "2001:db8:fffd:23::1", "src": "10.255.2.1", "dst": "10.255.3.1", "peer_asn": 65030, "pl_in_v4": "PL-OVERLAY-IN-DANANG", "pl_in_v6": "PLV6-DANANG-IN"},
            {"id": 112, "tier": "backup", "desc": "GRE-IPsec Backup Hanoi-to-HCMC (ISP-B)", "local_v4": "10.253.112.2", "peer_v4": "10.253.112.1", "local_v6": "2001:db8:fffd:112::1", "peer_v6": "2001:db8:fffd:112::0", "src": "10.255.2.5", "dst": "10.255.1.5", "peer_asn": 65010, "pl_in_v4": "PL-OVERLAY-IN-HCMC", "pl_in_v6": "PLV6-HCMC-IN"},
            {"id": 123, "tier": "backup", "desc": "GRE-IPsec Backup Hanoi-to-DaNang (ISP-B)", "local_v4": "10.253.123.1", "peer_v4": "10.253.123.2", "local_v6": "2001:db8:fffd:123::0", "peer_v6": "2001:db8:fffd:123::1", "src": "10.255.2.5", "dst": "10.255.3.5", "peer_asn": 65030, "pl_in_v4": "PL-OVERLAY-IN-DANANG", "pl_in_v6": "PLV6-DANANG-IN"},
        ],
        "svis": [
            {"vlan": 20, "desc": "R&D Engineering Gateway", "ip1": "10.20.0.2", "ip2": "10.20.0.3", "mask": "255.255.224.0", "vip": "10.20.0.1", "v6_prefix": "2001:db8:20:20", "helper": True},
            {"vlan": 50, "desc": "Voice Gateway Hanoi", "ip1": "10.20.40.2", "ip2": "10.20.40.3", "mask": "255.255.254.0", "vip": "10.20.40.1", "v6_prefix": "2001:db8:20:50", "helper": True},
            {"vlan": 60, "desc": "Guest Gateway Hanoi", "ip1": "10.20.42.2", "ip2": "10.20.42.3", "mask": "255.255.254.0", "vip": "10.20.42.1", "v6_prefix": "2001:db8:20:60", "helper": True},
            {"vlan": 70, "desc": "IoT Lab Gateway Hanoi", "ip1": "10.20.36.2", "ip2": "10.20.36.3", "mask": "255.255.252.0", "vip": "10.20.36.1", "v6_prefix": "2001:db8:20:70", "helper": True},
            {"vlan": 80, "desc": "AI Compute Services Gateway", "ip1": "10.20.32.2", "ip2": "10.20.32.3", "mask": "255.255.252.0", "vip": "10.20.32.1", "v6_prefix": "2001:db8:20:80", "helper": False},
            {"vlan": 99, "desc": "Management SVI", "ip1": "10.20.44.2", "ip2": "10.20.44.3", "mask": "255.255.255.0", "vip": "10.20.44.1", "v6_prefix": "2001:db8:20:99", "helper": False},
        ],
    },
    "DANANG": {
        "prefix": "DANANG",
        "site_label": "Branch Da Nang Logistics",
        "asn": 65030,
        "lo_edge": "10.254.30.1",
        "lov6_edge": "2001:db8:fffe::30",
        "lo_sw1": "10.254.30.2",
        "lov6_sw1": "2001:db8:fffe::31",
        "lo_sw2": "10.254.30.3",
        "lov6_sw2": "2001:db8:fffe::32",
        "lo_net": "10.254.30.0",
        "lo_agg": "10.254.30.0/24",
        "site_net": "10.30.0.0",
        "site_agg": "10.30.0.0/16",
        "site_v6_agg": "2001:db8:30::/48",
        "edge_p2p_1_net": "10.255.30.0",
        "edge_p2p_1_sw": "10.255.30.1",
        "edge_p2p_1_rtr": "10.255.30.2",
        "edge_v6_1_sw": "2001:db8:ffff:301::0/127",
        "edge_v6_1_rtr": "2001:db8:ffff:301::1/127",
        "edge_p2p_2_net": "10.255.30.4",
        "edge_p2p_2_sw": "10.255.30.5",
        "edge_p2p_2_rtr": "10.255.30.6",
        "edge_v6_2_sw": "2001:db8:ffff:302::0/127",
        "edge_v6_2_rtr": "2001:db8:ffff:302::1/127",
        "ispa_net": "10.255.3.0",
        "ispa_local": "10.255.3.1",
        "ispa_peer": "10.255.3.2",
        "ispa_v6_local": "2001:db8:ffff:3::0",
        "ispa_v6_peer": "2001:db8:ffff:3::1",
        "ispb_net": "10.255.3.4",
        "ispb_local": "10.255.3.5",
        "ispb_peer": "10.255.3.6",
        "ispb_v6_local": "2001:db8:ffff:13::0",
        "ispb_v6_peer": "2001:db8:ffff:13::1",
        "sw1_active": [70],
        "sw2_active": [30, 50, 60, 80, 99],
        "po_vlans": [30, 50, 60, 70, 80, 99],
        "acc_vlans": [30, 50, 60, 70, 99],
        "snoop_vlans": [30, 50, 60, 70],
        "mgmt_net": "10.30.88.0",
        "mgmt_vip": "10.30.88.1",
        "acc_mgmt_ip": "10.30.88.11",
        "guest_vip": "10.30.86.1",
        "iot_vip": "10.30.0.1",
        "local_srv_net": "10.30.80.0",
        "local_srv_v6": "2001:db8:30:80::/64",
        "voice_wc": "10.30.84.0 0.0.1.255",
        "nat_permits": [
            "10.30.64.0 0.0.15.255",
            "10.30.80.0 0.0.3.255",
            "10.30.84.0 0.0.1.255",
            "10.30.86.0 0.0.1.255",
        ],
        "pl_isp_out": "PL-DANANG-OUT",
        "plv6_out": "PLV6-DANANG-OUT",
        "rm_overlay_out": "RM-INTERSITE-DANANG-OUT",
        "pl_overlay_in_defs": (
            "ip prefix-list PL-OVERLAY-IN-HCMC seq 10 permit 10.10.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-HCMC seq 15 permit 10.254.10.0/24\n"
            "ip prefix-list PL-OVERLAY-IN-HANOI seq 10 permit 10.20.0.0/16\n"
            "ip prefix-list PL-OVERLAY-IN-HANOI seq 15 permit 10.254.20.0/24"
        ),
        "plv6_in_defs": (
            "ipv6 prefix-list PLV6-HCMC-IN seq 10 permit 2001:db8:10::/48\n"
            "ipv6 prefix-list PLV6-HANOI-IN seq 10 permit 2001:db8:20::/48"
        ),
        "tunnels": [
            {"id": 13, "tier": "primary", "desc": "GRE-IPsec Primary DaNang-to-HCMC (ISP-A)", "local_v4": "10.253.13.2", "peer_v4": "10.253.13.1", "local_v6": "2001:db8:fffd:13::1", "peer_v6": "2001:db8:fffd:13::0", "src": "10.255.3.1", "dst": "10.255.1.1", "peer_asn": 65010, "pl_in_v4": "PL-OVERLAY-IN-HCMC", "pl_in_v6": "PLV6-HCMC-IN"},
            {"id": 23, "tier": "primary", "desc": "GRE-IPsec Primary DaNang-to-Hanoi (ISP-A)", "local_v4": "10.253.23.2", "peer_v4": "10.253.23.1", "local_v6": "2001:db8:fffd:23::1", "peer_v6": "2001:db8:fffd:23::0", "src": "10.255.3.1", "dst": "10.255.2.1", "peer_asn": 65020, "pl_in_v4": "PL-OVERLAY-IN-HANOI", "pl_in_v6": "PLV6-HANOI-IN"},
            {"id": 113, "tier": "backup", "desc": "GRE-IPsec Backup DaNang-to-HCMC (ISP-B)", "local_v4": "10.253.113.2", "peer_v4": "10.253.113.1", "local_v6": "2001:db8:fffd:113::1", "peer_v6": "2001:db8:fffd:113::0", "src": "10.255.3.5", "dst": "10.255.1.5", "peer_asn": 65010, "pl_in_v4": "PL-OVERLAY-IN-HCMC", "pl_in_v6": "PLV6-HCMC-IN"},
            {"id": 123, "tier": "backup", "desc": "GRE-IPsec Backup DaNang-to-Hanoi (ISP-B)", "local_v4": "10.253.123.2", "peer_v4": "10.253.123.1", "local_v6": "2001:db8:fffd:123::1", "peer_v6": "2001:db8:fffd:123::0", "src": "10.255.3.5", "dst": "10.255.2.5", "peer_asn": 65020, "pl_in_v4": "PL-OVERLAY-IN-HANOI", "pl_in_v6": "PLV6-HANOI-IN"},
        ],
        "svis": [
            {"vlan": 30, "desc": "Logistics Operations Gateway", "ip1": "10.30.64.2", "ip2": "10.30.64.3", "mask": "255.255.240.0", "vip": "10.30.64.1", "v6_prefix": "2001:db8:30:30", "helper": True},
            {"vlan": 50, "desc": "Voice Gateway Da Nang", "ip1": "10.30.84.2", "ip2": "10.30.84.3", "mask": "255.255.254.0", "vip": "10.30.84.1", "v6_prefix": "2001:db8:30:50", "helper": True},
            {"vlan": 60, "desc": "Guest Gateway Da Nang", "ip1": "10.30.86.2", "ip2": "10.30.86.3", "mask": "255.255.254.0", "vip": "10.30.86.1", "v6_prefix": "2001:db8:30:60", "helper": True},
            {"vlan": 70, "desc": "Warehouse IoT Smart Devices Gateway (16k hosts)", "ip1": "10.30.0.2", "ip2": "10.30.0.3", "mask": "255.255.192.0", "vip": "10.30.0.1", "v6_prefix": "2001:db8:30:70", "helper": True},
            {"vlan": 80, "desc": "WMS Server Gateway Da Nang", "ip1": "10.30.80.2", "ip2": "10.30.80.3", "mask": "255.255.252.0", "vip": "10.30.80.1", "v6_prefix": "2001:db8:30:80", "helper": False},
            {"vlan": 99, "desc": "Management SVI", "ip1": "10.30.88.2", "ip2": "10.30.88.3", "mask": "255.255.255.0", "vip": "10.30.88.1", "v6_prefix": "2001:db8:30:99", "helper": False},
        ],
    },
}


def strip_trailing_end(cfg_text):
    lines = [ln for ln in cfg_text.splitlines() if ln.strip().lower() != "end"]
    return "\n".join(lines) + "\n"


def write_cfg(rel_path, content):
    p = CFG_ROOT / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def main():
    site_paths = {
        "HCMC": {
            "core_dir": "hq-hcmc/core",
            "acc_dir": "hq-hcmc/access",
            "wan_dir": "hq-hcmc/wan",
            "cons_dir": "HQ_Startup_Configs",
        },
        "HANOI": {
            "core_dir": "branch-hanoi/switches",
            "acc_dir": "branch-hanoi/switches",
            "wan_dir": "branch-hanoi/wan",
            "cons_dir": "Hanoi_Startup_Configs",
        },
        "DANANG": {
            "core_dir": "branch-danang/switches",
            "acc_dir": "branch-danang/switches",
            "wan_dir": "branch-danang/wan",
            "cons_dir": "DaNang_Startup_Configs",
        },
    }

    for key, sc in SITES.items():
        sp = site_paths[key]
        p = sc["prefix"]

        # Core SW01 & SW02
        for idx in (1, 2):
            c_base = build_core_switch_phase2(sc, idx)
            c_p3 = build_core_switch_phase3_addon(sc, idx)
            c_p4 = build_core_switch_phase4_addon(sc, idx)
            write_cfg(f"{sp['core_dir']}/{p}-CORE-SW0{idx}.cfg", c_base)
            write_cfg(f"{sp['core_dir']}/{p}-CORE-SW0{idx}-phase3-addon.cfg", c_p3)
            write_cfg(f"{sp['core_dir']}/{p}-CORE-SW0{idx}-phase4-addon.cfg", c_p4)

            merged_core = strip_trailing_end(c_base) + strip_trailing_end(c_p3) + c_p4
            (CONSOLIDATED_ROOT / sp["cons_dir"]).mkdir(parents=True, exist_ok=True)
            (CONSOLIDATED_ROOT / sp["cons_dir"] / f"{p}-CORE-SW0{idx}-startup-config.cfg").write_text(merged_core, encoding="utf-8")

        # Access SW01
        a_base, a_p4 = build_access_switch_configs(sc)
        write_cfg(f"{sp['acc_dir']}/{p}-ACC-SW01.cfg", a_base)
        write_cfg(f"{sp['acc_dir']}/{p}-ACC-SW01-phase4-addon.cfg", a_p4)
        merged_acc = strip_trailing_end(a_base) + a_p4
        (CONSOLIDATED_ROOT / sp["cons_dir"] / f"{p}-ACC-SW01-startup-config.cfg").write_text(merged_acc, encoding="utf-8")

        # Edge RTR01
        e_base, e_p4, e_sla = build_edge_router_configs(sc)
        write_cfg(f"{sp['wan_dir']}/{p}-EDGE-RTR01.cfg", e_base)
        write_cfg(f"{sp['wan_dir']}/{p}-EDGE-RTR01-phase4-addon.cfg", e_p4)
        write_cfg(f"{sp['wan_dir']}/{p}-EDGE-RTR01-advanced-ipsla.cfg", e_sla)
        merged_edge = strip_trailing_end(e_base) + strip_trailing_end(e_p4) + e_sla
        (CONSOLIDATED_ROOT / sp["cons_dir"] / f"{p}-EDGE-RTR01-startup-config.cfg").write_text(merged_edge, encoding="utf-8")

    # Data Center Spine & Leaf
    spine_cfg, leaf_cfg = build_dc_configs()
    write_cfg("hq-hcmc/distribution/HCMC-DC-SPINE01.cfg", spine_cfg)
    write_cfg("hq-hcmc/distribution/HCMC-DC-LEAF01.cfg", leaf_cfg)
    (CONSOLIDATED_ROOT / "HQ_Startup_Configs" / "HCMC-DC-SPINE01-startup-config.cfg").write_text(spine_cfg, encoding="utf-8")
    (CONSOLIDATED_ROOT / "HQ_Startup_Configs" / "HCMC-DC-LEAF01-startup-config.cfg").write_text(leaf_cfg, encoding="utf-8")

    # Central DHCP/DNS/NTP Server
    srv_cfg = build_central_services_config()
    write_cfg("shared/services/central-dhcp-services.cfg", srv_cfg)
    (CONSOLIDATED_ROOT / "HQ_Startup_Configs" / "HQ-SERVICES-SRV01-startup-config.cfg").write_text(srv_cfg, encoding="utf-8")

    # ISPs
    ispa_cfg, ispb_cfg = build_isp_configs()
    write_cfg("isp/ISP-A-RTR01.cfg", ispa_cfg)
    write_cfg("isp/ISP-B-RTR01.cfg", ispb_cfg)
    (CONSOLIDATED_ROOT / "ISP_Startup_Configs").mkdir(parents=True, exist_ok=True)
    (CONSOLIDATED_ROOT / "ISP_Startup_Configs" / "ISP-A-RTR01-startup-config.cfg").write_text(ispa_cfg, encoding="utf-8")
    (CONSOLIDATED_ROOT / "ISP_Startup_Configs" / "ISP-B-RTR01-startup-config.cfg").write_text(ispb_cfg, encoding="utf-8")

    print("[OK] Successfully rebuilt all 38 modular configs + 17 consolidated startup-configs.")


if __name__ == "__main__":
    main()
