# Danh Mục Thiết Bị và Ánh Xạ Cổng (Device Inventory & Interface Mapping)

Tài liệu này định nghĩa chi tiết danh sách 20 node mô phỏng (17 thiết bị hạ tầng mạng & dịch vụ + 3 máy trạm kiểm thử đầu cuối VPCS) và 32 đường liên kết chuẩn hóa trong môi trường GNS3 (`lab/gns3/project-files/TVI-Lab/TVI-Lab.gns3`).

---

## 1. Danh Mục Thiết Bị Mô Phỏng Trong Lab (Lab Node Inventory)

| Device Hostname | Vai Trò | Site | NOS / Image | RAM / vCPU | Console | Loopback0 / Mgmt IPv4 | Loopback0 IPv6 |
|---|---|---|---|---|---:|---|---|
| `ISP-A-RTR01` | Service Provider A Core | ISP Cloud | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5000` | `10.254.101.1/32` | `2001:db8:fffe::101/128` |
| `ISP-B-RTR01` | Service Provider B Core | ISP Cloud | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5002` | `10.254.102.1/32` | `2001:db8:fffe::102/128` |
| `HCMC-EDGE-RTR01` | WAN Edge Router | HCMC HQ | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5004` | `10.254.10.1/32` | `2001:db8:fffe::10/128` |
| `HCMC-CORE-SW01` | Core/Distribution Switch 1 | HCMC HQ | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5006` | `10.254.10.2/32` (`10.10.44.2`) | `2001:db8:fffe::11/128` |
| `HCMC-CORE-SW02` | Core/Distribution Switch 2 | HCMC HQ | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5008` | `10.254.10.3/32` (`10.10.44.3`) | `2001:db8:fffe::12/128` |
| `HCMC-ACC-SW01` | Access Switch Users | HCMC HQ | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5010` | `10.10.44.11/24` | `2001:db8:10:99::11/64` |
| `HCMC-DC-SPINE01` | Data Center Spine Switch | HCMC HQ | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5012` | `10.254.10.4/32` | `2001:db8:fffe::14/128` |
| `HCMC-DC-LEAF01` | Data Center Leaf Switch | HCMC HQ | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5014` | `10.254.10.5/32` | `2001:db8:fffe::15/128` |
| `HQ-SERVICES-SRV01` | Central DHCP & DNS Server | HCMC HQ | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5016` | `10.10.32.10/22` (`.11` DNS) | `2001:db8:10:80::10/64` |
| `HANOI-EDGE-RTR01` | WAN Edge Router | Hanoi R&D | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5018` | `10.254.20.1/32` | `2001:db8:fffe::20/128` |
| `HANOI-CORE-SW01` | Core/Distribution Switch 1 | Hanoi R&D | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5020` | `10.254.20.2/32` (`10.20.44.2`) | `2001:db8:fffe::21/128` |
| `HANOI-CORE-SW02` | Core/Distribution Switch 2 | Hanoi R&D | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5022` | `10.254.20.3/32` (`10.20.44.3`) | `2001:db8:fffe::22/128` |
| `HANOI-ACC-SW01` | Access Switch R&D | Hanoi R&D | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5024` | `10.20.44.11/24` | `2001:db8:20:99::11/64` |
| `DANANG-EDGE-RTR01`| WAN Edge Router | Da Nang Log | Cisco vIOS-L3 (`15.9(3)M6`) | 512MB / 1 vCPU | `5026` | `10.254.30.1/32` | `2001:db8:fffe::30/128` |
| `DANANG-CORE-SW01` | Core/Distribution Switch 1 | Da Nang Log | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5028` | `10.254.30.2/32` (`10.30.88.2`) | `2001:db8:fffe::31/128` |
| `DANANG-CORE-SW02` | Core/Distribution Switch 2 | Da Nang Log | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5030` | `10.254.30.3/32` (`10.30.88.3`) | `2001:db8:fffe::32/128` |
| `DANANG-ACC-SW01` | Access Switch Warehouse | Da Nang Log | Cisco vIOS-L2 (`15.2`) | 1024MB / 1 vCPU | `5032` | `10.30.88.11/24` | `2001:db8:30:99::11/64` |
| `HCMC-PC01` | Corporate Test Host (VLAN 40) | HCMC HQ | GNS3 VPCS | 2MB | `5034` | DHCP (`10.10.0.100+`) | SLAAC |
| `HANOI-PC01` | R&D Test Host (VLAN 20) | Hanoi R&D | GNS3 VPCS | 2MB | `5036` | DHCP Relay (`10.20.0.100+`) | SLAAC |
| `DANANG-IOT01` | Warehouse IoT Host (VLAN 70) | Da Nang Log | GNS3 VPCS | 2MB | `5038` | DHCP Relay (`10.30.0.100+`) | SLAAC |

*Lưu ý chuẩn hóa GNS3 Template:* Toàn bộ 11 node `vIOS-L2` sử dụng `"port_name_format": "GigabitEthernet{1}/{0}"` với `"port_segment_size": 4` (tạo 4 slot $\times$ 4 cổng: `Gi0/0-3`, `Gi1/0-3`, `Gi2/0-3`, `Gi3/0-3`), khớp 100% giữa nhãn cổng GNS3 GUI và tên interface thật trong Cisco IOS.

---

## 2. Bảng Nối Dây Chi Tiết (Interface Interconnection Mapping — 32 Links)

### 2.1. WAN & ISP Demarcation Links (Dual-ISP + IXP Transit)

| Node A (Cổng) | Node B (Cổng) | Kiểu Đường Truyền | IPv4 A / IPv4 B | IPv6 A / IPv6 B (RFC 6164 `/127`) | Mục Đích |
|---|---|---|---|---|---|
| `HCMC-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/1 | Point-to-Point L3 | `10.255.1.1/30` — `.2/30` | `2001:db8:ffff:1::0/127` — `::1/127` | ISP-A Primary Underlay |
| `HCMC-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/1 | Point-to-Point L3 | `10.255.1.5/30` — `.6/30` | `2001:db8:ffff:11::0/127` — `::1/127` | ISP-B Backup Underlay |
| `HANOI-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/2 | Point-to-Point L3 | `10.255.2.1/30` — `.2/30` | `2001:db8:ffff:2::0/127` — `::1/127` | ISP-A Primary Underlay |
| `HANOI-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/2 | Point-to-Point L3 | `10.255.2.5/30` — `.6/30` | `2001:db8:ffff:12::0/127` — `::1/127` | ISP-B Backup Underlay |
| `DANANG-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/3 | Point-to-Point L3 | `10.255.3.1/30` — `.2/30` | `2001:db8:ffff:3::0/127` — `::1/127` | ISP-A Primary Underlay |
| `DANANG-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/3 | Point-to-Point L3 | `10.255.3.5/30` — `.6/30` | `2001:db8:ffff:13::0/127` — `::1/127` | ISP-B Backup Underlay |
| `ISP-A-RTR01` Gi0/0 | `ISP-B-RTR01` Gi0/0 | Point-to-Point L3 | `10.255.100.1/30` — `.2/30` | `2001:db8:ffff:100::0/127` — `::1/127` | Inter-ISP IXP Transit (eBGP) |

### 2.2. HCMC HQ Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `HCMC-CORE-SW01` Gi0/0 | `HCMC-EDGE-RTR01` Gi0/0 | Routed L3 (`10.255.10.0/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `HCMC-CORE-SW02` Gi0/0 | `HCMC-EDGE-RTR01` Gi0/3 | Routed L3 (`10.255.10.4/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `HCMC-CORE-SW01` Gi0/1-2 | `HCMC-CORE-SW02` Gi0/1-2 | 802.3ad LACP `Po1` | 802.1Q Trunk (VLAN `10,40,50,60,70,80,99`) + OSPF VLAN 99 |
| `HCMC-CORE-SW01` Gi0/3 | `HCMC-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN `10,40,60,80` |
| `HCMC-CORE-SW02` Gi0/3 | `HCMC-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN `50,70,99` |
| `HCMC-CORE-SW01` Gi1/0 | `HCMC-DC-SPINE01` Gi0/1 | Routed L3 (`10.255.11.0/30`) | OSPF P2P Underlay to DC |
| `HCMC-CORE-SW02` Gi1/0 | `HCMC-DC-SPINE01` Gi0/2 | Routed L3 (`10.255.11.4/30`) | OSPF P2P Underlay to DC |
| `HCMC-DC-SPINE01` Gi0/0 | `HCMC-DC-LEAF01` Gi0/0 | Routed L3 (`10.255.12.0/30`) | Spine-Leaf Fabric Underlay |
| `HCMC-CORE-SW01` Gi1/1 | `HQ-SERVICES-SRV01` Gi0/0 | Access VLAN 80 | Central DHCP (`10.10.32.10`) & DNS (`10.10.32.11`) |
| `HCMC-ACC-SW01` Gi0/3 | `HCMC-PC01` e0 | Access VLAN 40 (+ Voice 50) | Corporate Test Workstation |

### 2.3. Hanoi R&D Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `HANOI-CORE-SW01` Gi0/0 | `HANOI-EDGE-RTR01` Gi0/0 | Routed L3 (`10.255.20.0/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `HANOI-CORE-SW02` Gi0/0 | `HANOI-EDGE-RTR01` Gi0/3 | Routed L3 (`10.255.20.4/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `HANOI-CORE-SW01` Gi0/1-2 | `HANOI-CORE-SW02` Gi0/1-2 | 802.3ad LACP `Po1` | 802.1Q Trunk (VLAN `20,50,60,70,80,99`) + OSPF VLAN 99 |
| `HANOI-CORE-SW01` Gi0/3 | `HANOI-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN `20,80` |
| `HANOI-CORE-SW02` Gi0/3 | `HANOI-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN `50,60,70,99` |
| `HANOI-ACC-SW01` Gi0/3 | `HANOI-PC01` e0 | Access VLAN 20 (+ Voice 50) | R&D Engineer Test Workstation |

### 2.4. Da Nang Logistics Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `DANANG-CORE-SW01` Gi0/0 | `DANANG-EDGE-RTR01` Gi0/0 | Routed L3 (`10.255.30.0/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `DANANG-CORE-SW02` Gi0/0 | `DANANG-EDGE-RTR01` Gi0/3 | Routed L3 (`10.255.30.4/30`) | OSPFv2/OSPFv3 P2P Area 0 |
| `DANANG-CORE-SW01` Gi0/1-2 | `DANANG-CORE-SW02` Gi0/1-2 | 802.3ad LACP `Po1` | 802.1Q Trunk (VLAN `30,50,60,70,80,99`) + OSPF VLAN 99 |
| `DANANG-CORE-SW01` Gi0/3 | `DANANG-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN `70` |
| `DANANG-CORE-SW02` Gi0/3 | `DANANG-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN `30,50,60,80,99` |
| `DANANG-ACC-SW01` Gi1/0 | `DANANG-IOT01` e0 | Access VLAN 70 | Warehouse IoT Test Endpoint |
