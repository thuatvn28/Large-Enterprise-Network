# Danh Mục Thiết Bị và Ánh Xạ Cổng (Device Inventory & Interface Mapping)

Tài liệu này định nghĩa chi tiết danh sách thiết bị, vai trò, image hệ điều hành, tài nguyên phần cứng mô phỏng và bảng nối dây interface chuẩn hóa cho môi trường Lab (EVE-NG / GNS3).

---

## 1. Danh Mục Thiết Bị Mô Phỏng Trong Lab (Lab Node Inventory)

| Device Hostname | Vai Trò | Site | NOS / Image Đề Xuất | RAM / vCPU | Loopback0 IPv4 | Loopback0 IPv6 |
|---|---|---|---|---|---|---|
| `ISP-A-RTR01` | Service Provider A Core | ISP Cloud | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.101.1/32` | `2001:db8:fffe::101/128` |
| `ISP-B-RTR01` | Service Provider B Core | ISP Cloud | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.102.1/32` | `2001:db8:fffe::102/128` |
| `HCMC-EDGE-RTR01` | WAN Edge Router | HCMC HQ | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.10.1/32` | `2001:db8:fffe::10/128` |
| `HCMC-CORE-SW01` | Core/Distribution Switch 1 | HCMC HQ | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.10.2/32` | `2001:db8:fffe::11/128` |
| `HCMC-CORE-SW02` | Core/Distribution Switch 2 | HCMC HQ | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.10.3/32` | `2001:db8:fffe::12/128` |
| `HCMC-ACC-SW01` | Access Switch Users | HCMC HQ | Cisco IOL-L2 / vIOS-L2 | 512MB / 1 vCPU | `10.10.44.11/24` | - |
| `HCMC-DC-SPINE01` | Data Center Spine Switch | HCMC HQ | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.10.4/32` | `2001:db8:fffe::14/128` |
| `HCMC-DC-LEAF01` | Data Center Leaf Switch | HCMC HQ | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.10.5/32` | `2001:db8:fffe::15/128` |
| `HANOI-EDGE-RTR01`| WAN Edge Router | Hanoi R&D | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.20.1/32` | `2001:db8:fffe::20/128` |
| `HANOI-CORE-SW01`| Core/Distribution Switch 1 | Hanoi R&D | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.20.2/32` | `2001:db8:fffe::21/128` |
| `HANOI-CORE-SW02`| Core/Distribution Switch 2 | Hanoi R&D | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.20.3/32` | `2001:db8:fffe::22/128` |
| `HANOI-ACC-SW01` | Access Switch R&D | Hanoi R&D | Cisco IOL-L2 / vIOS-L2 | 512MB / 1 vCPU | `10.20.44.11/24` | - |
| `DANANG-EDGE-RTR01`| WAN Edge Router | Da Nang Log | Cisco IOL / vIOS-L3 | 512MB / 1 vCPU | `10.254.30.1/32` | `2001:db8:fffe::30/128` |
| `DANANG-CORE-SW01`| Core/Distribution Switch 1 | Da Nang Log | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.30.2/32` | `2001:db8:fffe::31/128` |
| `DANANG-CORE-SW02`| Core/Distribution Switch 2 | Da Nang Log | Cisco IOL-L2 / vIOS-L2 | 768MB / 1 vCPU | `10.254.30.3/32` | `2001:db8:fffe::32/128` |
| `DANANG-ACC-SW01`| Access Switch Warehouse | Da Nang Log | Cisco IOL-L2 / vIOS-L2 | 512MB / 1 vCPU | `10.30.88.11/24` | - |

*Tổng tài nguyên ước tính: 16 nodes ảo hóa tiêu tốn ~9.5 GB RAM, hoàn toàn chạy mượt mà trên máy tính lab cá nhân (RAM 16GB - 32GB).*

---

## 2. Bảng Nối Dây Chi Tiết (Interface Interconnection Mapping)

### 2.1. WAN & ISP Demarcation Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Đường Truyền | IP Interface A | IP Interface B | Mục Đích |
|---|---|---|---|---|---|
| `HCMC-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/1 | Point-to-Point L3 | `10.255.1.1/30` | `10.255.1.2/30` | ISP-A Underlay Link |
| `HCMC-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/1 | Point-to-Point L3 | `10.255.1.5/30` | `10.255.1.6/30` | ISP-B Underlay Link |
| `HANOI-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/2 | Point-to-Point L3 | `10.255.2.1/30` | `10.255.2.2/30` | ISP-A Underlay Link |
| `HANOI-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/2 | Point-to-Point L3 | `10.255.2.5/30` | `10.255.2.6/30` | ISP-B Underlay Link |
| `DANANG-EDGE-RTR01` Gi0/1 | `ISP-A-RTR01` Gi0/3 | Point-to-Point L3 | `10.255.3.1/30` | `10.255.3.2/30` | ISP-A Underlay Link |
| `DANANG-EDGE-RTR01` Gi0/2 | `ISP-B-RTR01` Gi0/3 | Point-to-Point L3 | `10.255.3.5/30` | `10.255.3.6/30` | ISP-B Underlay Link |

Địa chỉ IPv6 trên các đường WAN dùng cùng mạng `/64` ở hai đầu; BGPv6 chạy MP-BGP trên các phiên IPv4 hiện có:

| Link | IPv6 edge | IPv6 ISP |
|---|---|---|
| HCMC Gi0/1 — ISP-A Gi0/1 | `2001:db8:ffff:1::1/64` | `2001:db8:ffff:1::2/64` |
| HCMC Gi0/2 — ISP-B Gi0/1 | `2001:db8:ffff:11::1/64` | `2001:db8:ffff:11::2/64` |
| Hanoi Gi0/1 — ISP-A Gi0/2 | `2001:db8:ffff:2::1/64` | `2001:db8:ffff:2::2/64` |
| Hanoi Gi0/2 — ISP-B Gi0/2 | `2001:db8:ffff:12::1/64` | `2001:db8:ffff:12::2/64` |
| Da Nang Gi0/1 — ISP-A Gi0/3 | `2001:db8:ffff:3::1/64` | `2001:db8:ffff:3::2/64` |
| Da Nang Gi0/2 — ISP-B Gi0/3 | `2001:db8:ffff:13::1/64` | `2001:db8:ffff:13::2/64` |

Các link OSPFv3 nội bộ dùng IPv6 link-local để lập láng giềng; prefix `/64` của SVI và loopback được quảng bá trong OSPFv3.

### 2.2. HCMC HQ Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `HCMC-CORE-SW01` Gi0/0 | `HCMC-EDGE-RTR01` Gi0/0 | Routed Link L3 (`10.255.10.0/30`) | OSPFv2/OSPFv3 Area 0 |
| `HCMC-CORE-SW02` Gi0/0 | `HCMC-EDGE-RTR01` Gi0/3 | Routed Link L3 (`10.255.10.4/30`) | OSPFv2/OSPFv3 Area 0 |
| `HCMC-CORE-SW01` Gi0/1-2| `HCMC-CORE-SW02` Gi0/1-2| 802.3ad LACP Port-Channel 1 | 802.1Q Trunk (VLAN 10,40,50,60,70,80,99) |
| `HCMC-CORE-SW01` Gi0/3 | `HCMC-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN chẵn |
| `HCMC-CORE-SW02` Gi0/3 | `HCMC-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN lẻ |
| `HCMC-CORE-SW01` Gi1/0 | `HCMC-DC-SPINE01` Gi0/1 | Routed Link L3 (`10.255.11.0/30`) | OSPF Underlay to DC |
| `HCMC-CORE-SW02` Gi1/0 | `HCMC-DC-SPINE01` Gi0/2 | Routed Link L3 (`10.255.11.4/30`) | OSPF Underlay to DC |
| `HCMC-DC-SPINE01` Gi0/0 | `HCMC-DC-LEAF01` Gi0/0 | Routed Link L3 (`10.255.12.0/30`) | Spine-Leaf Fabric Underlay |
| `HCMC-CORE-SW01` Gi1/1 | `HQ-SERVICES-SRV01` Eth0 | Access VLAN 80 | VPCS placeholder only; no DHCP/DNS service. Planned addresses `10.10.32.10` (DHCP) and `.11` (DNS) require a service VM/appliance |

### 2.3. Hanoi R&D Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `HANOI-CORE-SW01` Gi0/0 | `HANOI-EDGE-RTR01` Gi0/0| Routed Link L3 (`10.255.20.0/30`)| OSPFv2/OSPFv3 Area 0 |
| `HANOI-CORE-SW02` Gi0/0 | `HANOI-EDGE-RTR01` Gi0/3| Routed Link L3 (`10.255.20.4/30`)| OSPFv2/OSPFv3 Area 0 |
| `HANOI-CORE-SW01` Gi0/1-2| `HANOI-CORE-SW02` Gi0/1-2| 802.3ad LACP Port-Channel 1 | 802.1Q Trunk (VLAN 20,50,60,70,80,99) |
| `HANOI-CORE-SW01` Gi0/3 | `HANOI-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN 20,80 |
| `HANOI-CORE-SW02` Gi0/3 | `HANOI-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN 50,60,70,99 |

### 2.4. Da Nang Logistics Internal Links

| Node A (Cổng) | Node B (Cổng) | Kiểu Kết Nối | Ghi Chú Cấu Hình |
|---|---|---|---|
| `DANANG-CORE-SW01` Gi0/0 | `DANANG-EDGE-RTR01` Gi0/0| Routed Link L3 (`10.255.30.0/30`)| OSPFv2/OSPFv3 Area 0 |
| `DANANG-CORE-SW02` Gi0/0 | `DANANG-EDGE-RTR01` Gi0/3| Routed Link L3 (`10.255.30.4/30`)| OSPFv2/OSPFv3 Area 0 |
| `DANANG-CORE-SW01` Gi0/1-2| `DANANG-CORE-SW02` Gi0/1-2| 802.3ad LACP Port-Channel 1 | 802.1Q Trunk (VLAN 30,50,60,70,80,99) |
| `DANANG-CORE-SW01` Gi0/3 | `DANANG-ACC-SW01` Gi0/1 | 802.1Q Trunk Link | STP Root Primary VLAN 70 |
| `DANANG-CORE-SW02` Gi0/3 | `DANANG-ACC-SW01` Gi0/2 | 802.1Q Trunk Link | STP Root Primary VLAN 30,50,60,80,99 |
