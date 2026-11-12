# Bảng Phân Bổ VLAN, Subnet và Gateway (VLAN & Subnet Allocation)

Tài liệu này là **Nguồn Chuẩn Duy Nhất (Single Source of Truth)** cho toàn bộ quy hoạch địa chỉ IP, VLAN, First Hop Redundancy Protocol (FHRP - HSRP) và DHCP scopes của dự án TechViet Innovations (TVI).

---

## 1. Quy Hoạch VLAN Doanh Nghiệp Chuẩn Hóa

| VLAN ID | Tên Chuẩn | Mục Đích Sử Dụng | Mức Độ Ưu Tiên QoS | Áp Dụng Tại Site |
|---:|---|---|---|---|
| **10** | `EXEC_FINANCE` | Ban Lãnh đạo & Khối Tài chính | Standard Data | HCMC HQ |
| **20** | `RND_ENGINEERING` | Kỹ sư R&D, Lab AI & Phần mềm | Standard Data / High B/W | Hanoi R&D |
| **30** | `LOGISTICS_OPS` | Vận hành kho bãi, nhân viên Logistics | Standard Data | Da Nang Logistics |
| **40** | `CORP_USERS` | Nhân viên khối văn phòng chung | Standard Data | HCMC HQ |
| **50** | `VOICE` | Điện thoại IP (VoIP Endpoints) | **DSCP EF (Voice - Priority)** | HCMC, Hanoi, Da Nang |
| **60** | `GUEST` | Khách vãng lai, truy cập Internet cách ly | Best Effort | HCMC, Hanoi, Da Nang |
| **70** | `IOT` | Thiết bị IoT, cảm biến, camera, RFID | Best Effort / Scavenger | HCMC, Hanoi, Da Nang |
| **80** | `SERVER_DC` | Máy chủ nội bộ, Data Center, AI compute | Standard Data | HCMC, Hanoi, Da Nang |
| **99** | `MANAGEMENT` | Quản trị thiết bị mạng (In-band OAM) | Network Control | HCMC, Hanoi, Da Nang |
| **999** | `BLACKHOLE` | Cổng không sử dụng (Hardening shutdown) | N/A | Toàn bộ Switches |

---

## 2. Bảng Phân Bổ Chi Tiết IPv4 VLSM Từng Site

### 2.1. Trụ Sở Chính TP. Hồ Chí Minh (HCMC HQ - Block `10.10.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual Gateway (.1) | HSRP Core-01 (.2) | HSRP Core-02 (.3) | DHCP Scope |
|---:|---|---|---:|---|---|---|---|
| **40** | `CORP_USERS` | `10.10.0.0/19` | 8.190 | `10.10.0.1` | `10.10.0.2` | `10.10.0.3` | `10.10.0.100` - `10.10.31.254` |
| **80** | `SERVER_DC` | `10.10.32.0/22` | 1.022 | `10.10.32.1` | `10.10.32.2` | `10.10.32.3` | Tĩnh (DNS: `.11`, DHCP: `.10`) |
| **70** | `IOT` | `10.10.36.0/22` | 1.022 | `10.10.36.1` | `10.10.36.2` | `10.10.36.3` | `10.10.36.100` - `10.10.39.254` |
| **50** | `VOICE` | `10.10.40.0/23` | 510 | `10.10.40.1` | `10.10.40.2` | `10.10.40.3` | `10.10.40.100` - `10.10.41.254` |
| **60** | `GUEST` | `10.10.42.0/23` | 510 | `10.10.42.1` | `10.10.42.2` | `10.10.42.3` | `10.10.42.100` - `10.10.43.254` |
| **99** | `MANAGEMENT` | `10.10.44.0/24` | 254 | `10.10.44.1` | `10.10.44.2` | `10.10.44.3` | Tĩnh (Admin / Jump host) |
| **10** | `EXEC_FINANCE` | `10.10.48.0/24` | 254 | `10.10.48.1` | `10.10.48.2` | `10.10.48.3` | `10.10.48.100` - `10.10.48.254` |

### 2.2. Phân Viện R&D Hà Nội (Hanoi Branch - Block `10.20.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual Gateway (.1) | HSRP Core-01 (.2) | HSRP Core-02 (.3) | DHCP Helper IP |
|---:|---|---|---:|---|---|---|---|
| **20** | `RND_ENGINEERING`| `10.20.0.0/19` | 8.190 | `10.20.0.1` | `10.20.0.2` | `10.20.0.3` | `10.10.32.10` (HQ DHCP) |
| **80** | `SERVER_AI` | `10.20.32.0/22` | 1.022 | `10.20.32.1` | `10.20.32.2` | `10.20.32.3` | Tĩnh (AI Compute Clusters) |
| **70** | `IOT` | `10.20.36.0/22` | 1.022 | `10.20.36.1` | `10.20.36.2` | `10.20.36.3` | `10.10.32.10` (HQ DHCP) |
| **50** | `VOICE` | `10.20.40.0/23` | 510 | `10.20.40.1` | `10.20.40.2` | `10.20.40.3` | `10.10.32.10` (HQ DHCP) |
| **60** | `GUEST` | `10.20.42.0/23` | 510 | `10.20.42.1` | `10.20.42.2` | `10.20.42.3` | `10.10.32.10` (HQ DHCP) |
| **99** | `MANAGEMENT` | `10.20.44.0/24` | 254 | `10.20.44.1` | `10.20.44.2` | `10.20.44.3` | Tĩnh (Quản trị thiết bị) |

### 2.3. Trung Tâm Logistics Đà Nẵng (Da Nang Branch - Block `10.30.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual Gateway (.1) | HSRP Core-01 (.2) | HSRP Core-02 (.3) | DHCP Helper IP |
|---:|---|---|---:|---|---|---|---|
| **70** | `IOT_WAREHOUSE` | `10.30.0.0/18` | **16.382** | `10.30.0.1` | `10.30.0.2` | `10.30.0.3` | `10.10.32.10` (HQ DHCP) |
| **30** | `LOGISTICS_OPS` | `10.30.64.0/20` | 4.094 | `10.30.64.1` | `10.30.64.2` | `10.30.64.3` | `10.10.32.10` (HQ DHCP) |
| **80** | `SERVER_WMS` | `10.30.80.0/22` | 1.022 | `10.30.80.1` | `10.30.80.2` | `10.30.80.3` | Tĩnh (Hệ thống WMS Kho) |
| **50** | `VOICE` | `10.30.84.0/23` | 510 | `10.30.84.1` | `10.30.84.2` | `10.30.84.3` | `10.10.32.10` (HQ DHCP) |
| **60** | `GUEST` | `10.30.86.0/23` | 510 | `10.30.86.1` | `10.30.86.2` | `10.30.86.3` | `10.10.32.10` (HQ DHCP) |
| **99** | `MANAGEMENT` | `10.30.88.0/24` | 254 | `10.30.88.1` | `10.30.88.2` | `10.30.88.3` | Tĩnh (Quản trị thiết bị) |

---

## 3. Bảng Phân Bổ WAN, Transit & Tunnel Links

### 3.1. ISP Peering Underlay Links (`10.255.0.0/16`)

| Link Name | Subnet | Node A Interface & IP | Node B Interface & IP | Peering Protocol |
|---|---|---|---|---|
| **HCMC to ISP-A** | `10.255.1.0/30` | `HCMC-EDGE-RTR01` Gi0/1: `10.255.1.1` | `ISP-A-RTR01` Gi0/1: `10.255.1.2` | eBGP (AS 65010 - AS 65101) |
| **HCMC to ISP-B** | `10.255.1.4/30` | `HCMC-EDGE-RTR01` Gi0/2: `10.255.1.5` | `ISP-B-RTR01` Gi0/1: `10.255.1.6` | eBGP (AS 65010 - AS 65102) |
| **HANOI to ISP-A** | `10.255.2.0/30` | `HANOI-EDGE-RTR01` Gi0/1: `10.255.2.1` | `ISP-A-RTR01` Gi0/2: `10.255.2.2` | eBGP (AS 65020 - AS 65101) |
| **HANOI to ISP-B** | `10.255.2.4/30` | `HANOI-EDGE-RTR01` Gi0/2: `10.255.2.5` | `ISP-B-RTR01` Gi0/2: `10.255.2.6` | eBGP (AS 65020 - AS 65102) |
| **DANANG to ISP-A**| `10.255.3.0/30` | `DANANG-EDGE-RTR01` Gi0/1: `10.255.3.1`| `ISP-A-RTR01` Gi0/3: `10.255.3.2` | eBGP (AS 65030 - AS 65101) |
| **DANANG to ISP-B**| `10.255.3.4/30` | `DANANG-EDGE-RTR01` Gi0/2: `10.255.3.5`| `ISP-B-RTR01` Gi0/3: `10.255.3.6` | eBGP (AS 65030 - AS 65102) |

### 3.2. IPsec / GRE Overlay Tunnels (`10.253.0.0/16`)

| Tunnel Name | Subnet | Source Node & Tunnel IP | Destination Node & Tunnel IP | Overlay BGP |
|---|---|---|---|---|
| **Tunnel HCMC - Hanoi** | `10.253.12.0/30` | `HCMC-EDGE-RTR01` Tun12: `10.253.12.1` | `HANOI-EDGE-RTR01` Tun12: `10.253.12.2` | eBGP (AS 65010 - AS 65020) |
| **Tunnel HCMC - Da Nang**| `10.253.13.0/30` | `HCMC-EDGE-RTR01` Tun13: `10.253.13.1` | `DANANG-EDGE-RTR01` Tun13: `10.253.13.2`| eBGP (AS 65010 - AS 65030) |
| **Tunnel Hanoi - Da Nang**| `10.253.23.0/30` | `HANOI-EDGE-RTR01` Tun23: `10.253.23.1` | `DANANG-EDGE-RTR01` Tun23: `10.253.23.2`| eBGP (AS 65020 - AS 65030) |

---

## 4. Bảng Phân Bổ IPv6 Hierarchical (`2001:db8::/32`)

- **HCMC HQ:** `2001:db8:10::/48` (VLAN x tương ứng `2001:db8:10:x::/64`, Gateway Virtual `::1`)
- **Hanoi R&D:** `2001:db8:20::/48` (VLAN x tương ứng `2001:db8:20:x::/64`, Gateway Virtual `::1`)
- **Da Nang Logistics:** `2001:db8:30::/48` (VLAN x tương ứng `2001:db8:30:x::/64`, Gateway Virtual `::1`)
- **Transit Underlay:** `2001:db8:ffff::/48` (Point-to-point links dùng subnet `/127`)
- **Router Loopbacks:** `2001:db8:fffe::/64` (Mỗi router mang 1 địa chỉ `/128`)
- **IPsec Overlay:** `2001:db8:fffd::/64` (Tunnel IP dùng subnet `/127`)
