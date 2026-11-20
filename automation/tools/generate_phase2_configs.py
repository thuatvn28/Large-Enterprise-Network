#!/usr/bin/env python3
"""
generate_phase2_configs.py
Sinh toàn bộ file cấu hình hoàn chỉnh cho Phase 2 (Layer 2 & IP Services).
Tuân thủ nghiêm ngặt các nguyên tắc trong TVI_Phase2_L2_IP_Services_Implementation_Spec.md:
- VLANs chuẩn hóa 10, 20, 30, 40, 50, 60, 70, 80, 99, 999
- 802.1Q trunking với explicit allowed-vlan
- LACP active mode trên Port-Channel 1
- Rapid-PVST+ với root primary/secondary rõ ràng
- HSRPv2 cho cả IPv4 và IPv6 (Virtual IP .1 / ::1, Pri 110/100, preempt)
- DHCP Relay pointing to 10.10.32.10
- Cổng thừa đưa vào VLAN 999 và shutdown
"""

import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR_HQ_CORE = os.path.join(REPO_ROOT, "configurations", "hq-hcmc", "core")
OUTPUT_DIR_HQ_ACC = os.path.join(REPO_ROOT, "configurations", "hq-hcmc", "access")
OUTPUT_DIR_HQ_DC = os.path.join(REPO_ROOT, "configurations", "hq-hcmc", "distribution")
OUTPUT_DIR_HN_SW = os.path.join(REPO_ROOT, "configurations", "branch-hanoi", "switches")
OUTPUT_DIR_DN_SW = os.path.join(REPO_ROOT, "configurations", "branch-danang", "switches")
OUTPUT_DIR_SHARED = os.path.join(REPO_ROOT, "configurations", "shared", "services")

VLAN_DATABASE_GLOBAL = """!
vlan 10
 name EXEC_FINANCE
!
vlan 20
 name RND_ENGINEERING
!
vlan 30
 name LOGISTICS_OPS
!
vlan 40
 name CORP_USERS
!
vlan 50
 name VOICE
!
vlan 60
 name GUEST
!
vlan 70
 name IOT
!
vlan 80
 name SERVER_DC
!
vlan 99
 name MANAGEMENT
!
vlan 999
 name BLACKHOLE
!"""

MANAGEMENT_BASELINE = """!
no ip domain-lookup
ip domain-name tvi.internal
crypto key generate rsa modulus 2048
ip ssh version 2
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
!"""

def gen_hcmc_core1():
    return f"""!
hostname HCMC-CORE-SW01
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 10,40,60,80 root primary
spanning-tree vlan 50,70,99 root secondary
!
interface Port-channel1
 description LACP Trunk to HCMC-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to HCMC-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to HCMC-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to HCMC-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,99
 no shutdown
!
interface GigabitEthernet1/0
 description L3 Uplink to HCMC-DC-SPINE01
 no switchport
 ip address 10.255.11.1 255.255.255.252
 ipv6 address 2001:db8:ffff:11::1/127
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.10.2 255.255.255.255
 ipv6 address 2001:db8:fffe::11/128
!
interface Vlan10
 description Executive and Finance Gateway
 ip address 10.10.48.2 255.255.255.0
 ipv6 address 2001:db8:10:10::2/64
 standby version 2
 standby 10 ip 10.10.48.1
 standby 10 priority 110
 standby 10 preempt
 standby 10 ipv6 2001:db8:10:10::1/64
 no shutdown
!
interface Vlan40
 description Corporate Users Gateway
 ip address 10.10.0.2 255.255.224.0
 ipv6 address 2001:db8:10:40::2/64
 standby version 2
 standby 40 ip 10.10.0.1
 standby 40 priority 110
 standby 40 preempt
 standby 40 ipv6 2001:db8:10:40::1/64
 no shutdown
!
interface Vlan50
 description VoIP Voice Gateway
 ip address 10.10.40.2 255.255.254.0
 ipv6 address 2001:db8:10:50::2/64
 standby version 2
 standby 50 ip 10.10.40.1
 standby 50 priority 100
 standby 50 ipv6 2001:db8:10:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Wireless Gateway
 ip address 10.10.42.2 255.255.254.0
 ipv6 address 2001:db8:10:60::2/64
 standby version 2
 standby 60 ip 10.10.42.1
 standby 60 priority 110
 standby 60 preempt
 standby 60 ipv6 2001:db8:10:60::1/64
 no shutdown
!
interface Vlan70
 description IoT HQ Gateway
 ip address 10.10.36.2 255.255.252.0
 ipv6 address 2001:db8:10:70::2/64
 standby version 2
 standby 70 ip 10.10.36.1
 standby 70 priority 100
 standby 70 ipv6 2001:db8:10:70::1/64
 no shutdown
!
interface Vlan80
 description Data Center Services Gateway
 ip address 10.10.32.2 255.255.252.0
 ipv6 address 2001:db8:10:80::2/64
 standby version 2
 standby 80 ip 10.10.32.1
 standby 80 priority 110
 standby 80 preempt
 standby 80 ipv6 2001:db8:10:80::1/64
 no shutdown
!
interface Vlan99
 description Network Management SVI
 ip address 10.10.44.2 255.255.255.0
 ipv6 address 2001:db8:10:99::2/64
 standby version 2
 standby 99 ip 10.10.44.1
 standby 99 priority 100
 standby 99 ipv6 2001:db8:10:99::1/64
 no shutdown
!
interface GigabitEthernet1/1
 description HQ services server on VLAN 80
 switchport mode access
 switchport access vlan 80
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface range GigabitEthernet1/2 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_hcmc_core2():
    return f"""!
hostname HCMC-CORE-SW02
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 50,70,99 root primary
spanning-tree vlan 10,40,60,80 root secondary
!
interface Port-channel1
 description LACP Trunk to HCMC-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to HCMC-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to HCMC-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to HCMC-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,99
 no shutdown
!
interface GigabitEthernet1/0
 description L3 Uplink to HCMC-DC-SPINE01
 no switchport
 ip address 10.255.11.5 255.255.255.252
 ipv6 address 2001:db8:ffff:11::3/127
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.10.3 255.255.255.255
 ipv6 address 2001:db8:fffe::12/128
!
interface Vlan10
 description Executive and Finance Gateway
 ip address 10.10.48.3 255.255.255.0
 ipv6 address 2001:db8:10:10::3/64
 standby version 2
 standby 10 ip 10.10.48.1
 standby 10 priority 100
 standby 10 ipv6 2001:db8:10:10::1/64
 no shutdown
!
interface Vlan40
 description Corporate Users Gateway
 ip address 10.10.0.3 255.255.224.0
 ipv6 address 2001:db8:10:40::3/64
 standby version 2
 standby 40 ip 10.10.0.1
 standby 40 priority 100
 standby 40 ipv6 2001:db8:10:40::1/64
 no shutdown
!
interface Vlan50
 description VoIP Voice Gateway
 ip address 10.10.40.3 255.255.254.0
 ipv6 address 2001:db8:10:50::3/64
 standby version 2
 standby 50 ip 10.10.40.1
 standby 50 priority 110
 standby 50 preempt
 standby 50 ipv6 2001:db8:10:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Wireless Gateway
 ip address 10.10.42.3 255.255.254.0
 ipv6 address 2001:db8:10:60::3/64
 standby version 2
 standby 60 ip 10.10.42.1
 standby 60 priority 100
 standby 60 ipv6 2001:db8:10:60::1/64
 no shutdown
!
interface Vlan70
 description IoT HQ Gateway
 ip address 10.10.36.3 255.255.252.0
 ipv6 address 2001:db8:10:70::3/64
 standby version 2
 standby 70 ip 10.10.36.1
 standby 70 priority 110
 standby 70 preempt
 standby 70 ipv6 2001:db8:10:70::1/64
 no shutdown
!
interface Vlan80
 description Data Center Services Gateway
 ip address 10.10.32.3 255.255.252.0
 ipv6 address 2001:db8:10:80::3/64
 standby version 2
 standby 80 ip 10.10.32.1
 standby 80 priority 100
 standby 80 ipv6 2001:db8:10:80::1/64
 no shutdown
!
interface Vlan99
 description Network Management SVI
 ip address 10.10.44.3 255.255.255.0
 ipv6 address 2001:db8:10:99::3/64
 standby version 2
 standby 99 ip 10.10.44.1
 standby 99 priority 110
 standby 99 preempt
 standby 99 ipv6 2001:db8:10:99::1/64
 no shutdown
!
interface range GigabitEthernet1/1 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_hcmc_acc1():
    return f"""!
hostname HCMC-ACC-SW01
!
{MANAGEMENT_BASELINE}
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
!
ip dhcp snooping
ip dhcp snooping vlan 40,60,70
no ip dhcp snooping information option
!
interface GigabitEthernet0/1
 description Uplink Trunk to HCMC-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/2
 description Uplink Trunk to HCMC-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,40,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/3
 description Corporate User Port (VLAN 40)
 switchport mode access
 switchport access vlan 40
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet0/4
 description Executive/Finance Port (VLAN 10)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet0/5
 description Guest Wireless AP Port (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet0/6
 description IoT Camera/Sensor Port (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.10.44.11 255.255.255.0
 no shutdown
!
ip default-gateway 10.10.44.1
!
interface range GigabitEthernet0/7 - 24
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_hanoi_core1():
    return f"""!
hostname HANOI-CORE-SW01
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 20,80 root primary
spanning-tree vlan 50,60,70,99 root secondary
!
interface Port-channel1
 description LACP Trunk to HANOI-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to HANOI-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to HANOI-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to HANOI-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,99
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.20.2 255.255.255.255
 ipv6 address 2001:db8:fffe::21/128
!
interface Vlan20
 description R&D Engineering Gateway
 ip address 10.20.0.2 255.255.224.0
 ipv6 address 2001:db8:20:20::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 20 ip 10.20.0.1
 standby 20 priority 110
 standby 20 preempt
 standby 20 ipv6 2001:db8:20:20::1/64
 no shutdown
!
interface Vlan50
 description Voice Gateway Hanoi
 ip address 10.20.40.2 255.255.254.0
 ipv6 address 2001:db8:20:50::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 50 ip 10.20.40.1
 standby 50 priority 100
 standby 50 ipv6 2001:db8:20:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Gateway Hanoi
 ip address 10.20.42.2 255.255.254.0
 ipv6 address 2001:db8:20:60::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 60 ip 10.20.42.1
 standby 60 priority 100
 standby 60 ipv6 2001:db8:20:60::1/64
 no shutdown
!
interface Vlan70
 description IoT Lab Gateway Hanoi
 ip address 10.20.36.2 255.255.252.0
 ipv6 address 2001:db8:20:70::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 70 ip 10.20.36.1
 standby 70 priority 100
 standby 70 ipv6 2001:db8:20:70::1/64
 no shutdown
!
interface Vlan80
 description AI Compute Services Gateway
 ip address 10.20.32.2 255.255.252.0
 ipv6 address 2001:db8:20:80::2/64
 standby version 2
 standby 80 ip 10.20.32.1
 standby 80 priority 110
 standby 80 preempt
 standby 80 ipv6 2001:db8:20:80::1/64
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.20.44.2 255.255.255.0
 ipv6 address 2001:db8:20:99::2/64
 standby version 2
 standby 99 ip 10.20.44.1
 standby 99 priority 100
 standby 99 ipv6 2001:db8:20:99::1/64
 no shutdown
!
interface range GigabitEthernet1/0 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_hanoi_core2():
    return f"""!
hostname HANOI-CORE-SW02
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 50,60,70,99 root primary
spanning-tree vlan 20,80 root secondary
!
interface Port-channel1
 description LACP Trunk to HANOI-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to HANOI-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to HANOI-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to HANOI-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,99
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.20.3 255.255.255.255
 ipv6 address 2001:db8:fffe::22/128
!
interface Vlan20
 description R&D Engineering Gateway
 ip address 10.20.0.3 255.255.224.0
 ipv6 address 2001:db8:20:20::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 20 ip 10.20.0.1
 standby 20 priority 100
 standby 20 ipv6 2001:db8:20:20::1/64
 no shutdown
!
interface Vlan50
 description Voice Gateway Hanoi
 ip address 10.20.40.3 255.255.254.0
 ipv6 address 2001:db8:20:50::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 50 ip 10.20.40.1
 standby 50 priority 110
 standby 50 preempt
 standby 50 ipv6 2001:db8:20:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Gateway Hanoi
 ip address 10.20.42.3 255.255.254.0
 ipv6 address 2001:db8:20:60::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 60 ip 10.20.42.1
 standby 60 priority 110
 standby 60 preempt
 standby 60 ipv6 2001:db8:20:60::1/64
 no shutdown
!
interface Vlan70
 description IoT Lab Gateway Hanoi
 ip address 10.20.36.3 255.255.252.0
 ipv6 address 2001:db8:20:70::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 70 ip 10.20.36.1
 standby 70 priority 110
 standby 70 preempt
 standby 70 ipv6 2001:db8:20:70::1/64
 no shutdown
!
interface Vlan80
 description AI Compute Services Gateway
 ip address 10.20.32.3 255.255.252.0
 ipv6 address 2001:db8:20:80::3/64
 standby version 2
 standby 80 ip 10.20.32.1
 standby 80 priority 100
 standby 80 ipv6 2001:db8:20:80::1/64
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.20.44.3 255.255.255.0
 ipv6 address 2001:db8:20:99::3/64
 standby version 2
 standby 99 ip 10.20.44.1
 standby 99 priority 110
 standby 99 preempt
 standby 99 ipv6 2001:db8:20:99::1/64
 no shutdown
!
interface range GigabitEthernet1/0 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_hanoi_acc1():
    return f"""!
hostname HANOI-ACC-SW01
!
{MANAGEMENT_BASELINE}
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
!
ip dhcp snooping
ip dhcp snooping vlan 20,60,70
no ip dhcp snooping information option
!
interface GigabitEthernet0/1
 description Uplink Trunk to HANOI-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/2
 description Uplink Trunk to HANOI-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 20,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/3
 description R&D Engineer Workstation (VLAN 20)
 switchport mode access
 switchport access vlan 20
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet0/4
 description Guest Access Point (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet0/5
 description IoT Testbed (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.20.44.11 255.255.255.0
 no shutdown
!
ip default-gateway 10.20.44.1
!
interface range GigabitEthernet0/6 - 24
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_danang_core1():
    return f"""!
hostname DANANG-CORE-SW01
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 70 root primary
spanning-tree vlan 30,50,60,80,99 root secondary
!
interface Port-channel1
 description LACP Trunk to DANANG-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to DANANG-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to DANANG-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to DANANG-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,99
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.30.2 255.255.255.255
 ipv6 address 2001:db8:fffe::31/128
!
interface Vlan30
 description Logistics Operations Gateway
 ip address 10.30.64.2 255.255.240.0
 ipv6 address 2001:db8:30:30::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 30 ip 10.30.64.1
 standby 30 priority 100
 standby 30 ipv6 2001:db8:30:30::1/64
 no shutdown
!
interface Vlan50
 description Voice Gateway Da Nang
 ip address 10.30.84.2 255.255.254.0
 ipv6 address 2001:db8:30:50::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 50 ip 10.30.84.1
 standby 50 priority 100
 standby 50 ipv6 2001:db8:30:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Gateway Da Nang
 ip address 10.30.86.2 255.255.254.0
 ipv6 address 2001:db8:30:60::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 60 ip 10.30.86.1
 standby 60 priority 100
 standby 60 ipv6 2001:db8:30:60::1/64
 no shutdown
!
interface Vlan70
 description Warehouse IoT Smart Devices Gateway (16k hosts)
 ip address 10.30.0.2 255.255.192.0
 ipv6 address 2001:db8:30:70::2/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 70 ip 10.30.0.1
 standby 70 priority 110
 standby 70 preempt
 standby 70 ipv6 2001:db8:30:70::1/64
 no shutdown
!
interface Vlan80
 description WMS Server Gateway Da Nang
 ip address 10.30.80.2 255.255.252.0
 ipv6 address 2001:db8:30:80::2/64
 standby version 2
 standby 80 ip 10.30.80.1
 standby 80 priority 100
 standby 80 ipv6 2001:db8:30:80::1/64
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.30.88.2 255.255.255.0
 ipv6 address 2001:db8:30:99::2/64
 standby version 2
 standby 99 ip 10.30.88.1
 standby 99 priority 100
 standby 99 ipv6 2001:db8:30:99::1/64
 no shutdown
!
interface range GigabitEthernet1/0 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_danang_core2():
    return f"""!
hostname DANANG-CORE-SW02
!
{MANAGEMENT_BASELINE}
ip routing
ipv6 unicast-routing
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree vlan 30,50,60,80,99 root primary
spanning-tree vlan 70 root secondary
!
interface Port-channel1
 description LACP Trunk to DANANG-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,80,99
 no shutdown
!
interface GigabitEthernet0/1
 description Link 1 of LACP Po1 to DANANG-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/2
 description Link 2 of LACP Po1 to DANANG-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active
 no shutdown
!
interface GigabitEthernet0/3
 description Downlink Trunk to DANANG-ACC-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,99
 no shutdown
!
interface Loopback0
 description Management & Router ID
 ip address 10.254.30.3 255.255.255.255
 ipv6 address 2001:db8:fffe::32/128
!
interface Vlan30
 description Logistics Operations Gateway
 ip address 10.30.64.3 255.255.240.0
 ipv6 address 2001:db8:30:30::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 30 ip 10.30.64.1
 standby 30 priority 110
 standby 30 preempt
 standby 30 ipv6 2001:db8:30:30::1/64
 no shutdown
!
interface Vlan50
 description Voice Gateway Da Nang
 ip address 10.30.84.3 255.255.254.0
 ipv6 address 2001:db8:30:50::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 50 ip 10.30.84.1
 standby 50 priority 110
 standby 50 preempt
 standby 50 ipv6 2001:db8:30:50::1/64
 no shutdown
!
interface Vlan60
 description Guest Gateway Da Nang
 ip address 10.30.86.3 255.255.254.0
 ipv6 address 2001:db8:30:60::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 60 ip 10.30.86.1
 standby 60 priority 110
 standby 60 preempt
 standby 60 ipv6 2001:db8:30:60::1/64
 no shutdown
!
interface Vlan70
 description Warehouse IoT Smart Devices Gateway (16k hosts)
 ip address 10.30.0.3 255.255.192.0
 ipv6 address 2001:db8:30:70::3/64
 ip helper-address 10.10.32.10
 standby version 2
 standby 70 ip 10.30.0.1
 standby 70 priority 100
 standby 70 ipv6 2001:db8:30:70::1/64
 no shutdown
!
interface Vlan80
 description WMS Server Gateway Da Nang
 ip address 10.30.80.3 255.255.252.0
 ipv6 address 2001:db8:30:80::3/64
 standby version 2
 standby 80 ip 10.30.80.1
 standby 80 priority 110
 standby 80 preempt
 standby 80 ipv6 2001:db8:30:80::1/64
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.30.88.3 255.255.255.0
 ipv6 address 2001:db8:30:99::3/64
 standby version 2
 standby 99 ip 10.30.88.1
 standby 99 priority 110
 standby 99 preempt
 standby 99 ipv6 2001:db8:30:99::1/64
 no shutdown
!
interface range GigabitEthernet1/0 - 3
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_danang_acc1():
    return f"""!
hostname DANANG-ACC-SW01
!
{MANAGEMENT_BASELINE}
!
{VLAN_DATABASE_GLOBAL}
!
spanning-tree mode rapid-pvst
spanning-tree portfast default
spanning-tree portfast bpduguard default
!
ip dhcp snooping
ip dhcp snooping vlan 30,60,70
no ip dhcp snooping information option
!
interface GigabitEthernet0/1
 description Uplink Trunk to DANANG-CORE-SW01
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/2
 description Uplink Trunk to DANANG-CORE-SW02
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 30,50,60,70,99
 ip dhcp snooping trust
 no shutdown
!
interface GigabitEthernet0/3
 description Logistics Office Staff (VLAN 30)
 switchport mode access
 switchport access vlan 30
 switchport voice vlan 50
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface GigabitEthernet0/4
 description Warehouse Smart Camera (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet0/5
 description Automated Forklift / RFID Sensor (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 1.0
 no shutdown
!
interface GigabitEthernet0/6
 description Warehouse Guest AP (VLAN 60)
 switchport mode access
 switchport access vlan 60
 spanning-tree portfast
 storm-control broadcast level 1.0
 no shutdown
!
interface Vlan99
 description Management SVI
 ip address 10.30.88.11 255.255.255.0
 no shutdown
!
ip default-gateway 10.30.88.1
!
interface range GigabitEthernet0/7 - 24
 description Unused Ports - Isolated
 switchport access vlan 999
 shutdown
!"""

def gen_dhcp_server_config():
    return """!
! ==============================================================================
! CENTRAL DHCP CONFIGURATION (Cisco IOS Reference / Server Node)
! Primary DHCP Server Address: 10.10.32.10
! Primary DNS Server Address: 10.10.32.11
! Domain: tvi.internal
! ==============================================================================
!
! --- EXCLUDED ADDRESSES (Static IPs, HSRP Gateways, Infrastructure) ---
! HCMC HQ Exclusions
ip dhcp excluded-address 10.10.0.1 10.10.0.99
ip dhcp excluded-address 10.10.48.1 10.10.48.99
ip dhcp excluded-address 10.10.32.1 10.10.32.99
ip dhcp excluded-address 10.10.36.1 10.10.36.99
ip dhcp excluded-address 10.10.40.1 10.10.40.99
ip dhcp excluded-address 10.10.42.1 10.10.42.99
ip dhcp excluded-address 10.10.44.1 10.10.44.254

! Hanoi R&D Exclusions
ip dhcp excluded-address 10.20.0.1 10.20.0.99
ip dhcp excluded-address 10.20.32.1 10.20.32.99
ip dhcp excluded-address 10.20.36.1 10.20.36.99
ip dhcp excluded-address 10.20.40.1 10.20.40.99
ip dhcp excluded-address 10.20.42.1 10.20.42.99
ip dhcp excluded-address 10.20.44.1 10.20.44.254

! Da Nang Logistics Exclusions
ip dhcp excluded-address 10.30.0.1 10.30.0.99
ip dhcp excluded-address 10.30.64.1 10.30.64.99
ip dhcp excluded-address 10.30.80.1 10.30.80.99
ip dhcp excluded-address 10.30.84.1 10.30.84.99
ip dhcp excluded-address 10.30.86.1 10.30.86.99
ip dhcp excluded-address 10.30.88.1 10.30.88.254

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
!"""

def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"[OK] Generated: {path}")

def main():
    write_file(os.path.join(OUTPUT_DIR_HQ_CORE, "HCMC-CORE-SW01.cfg"), gen_hcmc_core1())
    write_file(os.path.join(OUTPUT_DIR_HQ_CORE, "HCMC-CORE-SW02.cfg"), gen_hcmc_core2())
    write_file(os.path.join(OUTPUT_DIR_HQ_ACC, "HCMC-ACC-SW01.cfg"), gen_hcmc_acc1())
    write_file(os.path.join(OUTPUT_DIR_HN_SW, "HANOI-CORE-SW01.cfg"), gen_hanoi_core1())
    write_file(os.path.join(OUTPUT_DIR_HN_SW, "HANOI-CORE-SW02.cfg"), gen_hanoi_core2())
    write_file(os.path.join(OUTPUT_DIR_HN_SW, "HANOI-ACC-SW01.cfg"), gen_hanoi_acc1())
    write_file(os.path.join(OUTPUT_DIR_DN_SW, "DANANG-CORE-SW01.cfg"), gen_danang_core1())
    write_file(os.path.join(OUTPUT_DIR_DN_SW, "DANANG-CORE-SW02.cfg"), gen_danang_core2())
    write_file(os.path.join(OUTPUT_DIR_DN_SW, "DANANG-ACC-SW01.cfg"), gen_danang_acc1())
    write_file(os.path.join(OUTPUT_DIR_SHARED, "central-dhcp-services.cfg"), gen_dhcp_server_config())

if __name__ == "__main__":
    main()
