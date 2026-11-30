# Bảng Phân Bổ VLAN, Subnet và Gateway (VLAN & Subnet Allocation — Single Source of Truth)

Tài liệu này là **Nguồn Chuẩn Duy Nhất (Single Source of Truth)** cho toàn bộ quy hoạch địa chỉ IPv4 VLSM, IPv6 Hierarchical, HSRPv2 Dual-Stack (tách Group IPv4 `V` và IPv6 `100+V`) và DHCP scopes tập trung của TechViet Innovations (TVI).

---

## 1. Quy Hoạch VLAN Doanh Nghiệp Chuẩn Hóa

| VLAN ID | Tên Chuẩn | Mục Đích Sử Dụng | Mức Độ Ưu Tiên QoS | HSRP v4 / v6 Grp | Áp Dụng Tại Site |
|---:|---|---|---|---|---|
| **10** | `EXEC_FINANCE` | Ban Lãnh đạo & Khối Tài chính | Business Data | `10` / `110` | HCMC HQ |
| **20** | `RND_ENGINEERING` | Kỹ sư R&D, Lab AI & Phần mềm | High B/W Data | `20` / `120` | Hanoi R&D |
| **30** | `LOGISTICS_OPS` | Vận hành kho bãi, nhân viên Logistics | Operations Data | `30` / `130` | Da Nang Logistics |
| **40** | `CORP_USERS` | Nhân viên khối văn phòng chung | Standard Data | `40` / `140` | HCMC HQ |
| **50** | `VOICE` | Điện thoại IP (VoIP Endpoints) | **DSCP EF (LLQ 20%)** | `50` / `150` | HCMC, Hanoi, Da Nang |
| **60** | `GUEST` | Khách vãng lai, truy cập Internet cách ly | Best Effort | `60` / `160` | HCMC, Hanoi, Da Nang |
| **70** | `IOT` | Thiết bị IoT, cảm biến, camera, RFID, AGV | Restricted Telemetry | `70` / `170` | HCMC, Hanoi, Da Nang |
| **80** | `SERVER_DC` | Máy chủ DC HQ (`DHCP .10 / DNS .11`), AI, WMS | Infrastructure | `80` / `180` | HCMC, Hanoi, Da Nang |
| **99** | `MANAGEMENT` | Quản trị thiết bị mạng (SSHv2 / SNMPv3 OAM) | Network Control | `99` / `199` | HCMC, Hanoi, Da Nang |
| **999** | `BLACKHOLE` | Cổng không sử dụng (`shutdown` cô lập) | N/A | — | Toàn bộ Switches |

---

## 2. Bảng Phân Bổ Chi Tiết IPv4 VLSM Từng Site

### 2.1. Trụ Sở Chính TP. Hồ Chí Minh (HCMC HQ — Block `10.10.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual GW (`.1`) | Core-01 (`.2`) | Core-02 (`.3`) | DHCP / Static Scope |
|---:|---|---|---:|---|---|---|---|
| **40** | `CORP_USERS` | `10.10.0.0/19` | 8,190 | `10.10.0.1` | `10.10.0.2` *(Act)* | `10.10.0.3` | `10.10.0.100` – `10.10.31.254` |
| **80** | `SERVER_DC` | `10.10.32.0/22` | 1,022 | `10.10.32.1` | `10.10.32.2` *(Act)* | `10.10.32.3` | Tĩnh (`DHCP .10`, `DNS/NTP .11`) |
| **70** | `IOT` | `10.10.36.0/22` | 1,022 | `10.10.36.1` | `10.10.36.2` | `10.10.36.3` *(Act)* | `10.10.36.100` – `10.10.39.254` |
| **50** | `VOICE` | `10.10.40.0/23` | 510 | `10.10.40.1` | `10.10.40.2` | `10.10.40.3` *(Act)* | `10.10.40.100` – `10.10.41.254` |
| **60** | `GUEST` | `10.10.42.0/23` | 510 | `10.10.42.1` | `10.10.42.2` *(Act)* | `10.10.42.3` | `10.10.42.100` – `10.10.43.254` |
| **99** | `MANAGEMENT` | `10.10.44.0/24` | 254 | `10.10.44.1` | `10.10.44.2` | `10.10.44.3` *(Act)* | Tĩnh (`ACC-SW01 .11`, Admin OAM) |
| **10** | `EXEC_FINANCE` | `10.10.48.0/24` | 254 | `10.10.48.1` | `10.10.48.2` *(Act)* | `10.10.48.3` | `10.10.48.100` – `10.10.48.254` |

### 2.2. Phân Viện R&D Hà Nội (Hanoi Branch — Block `10.20.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual GW (`.1`) | Core-01 (`.2`) | Core-02 (`.3`) | DHCP Relay / Static |
|---:|---|---|---:|---|---|---|---|
| **20** | `RND_ENGINEERING`| `10.20.0.0/19` | 8,190 | `10.20.0.1` | `10.20.0.2` *(Act)* | `10.20.0.3` | Relay $\rightarrow$ `10.10.32.10` |
| **80** | `SERVER_AI` | `10.20.32.0/22` | 1,022 | `10.20.32.1` | `10.20.32.2` *(Act)* | `10.20.32.3` | Tĩnh (AI Compute Clusters) |
| **70** | `IOT` | `10.20.36.0/22` | 1,022 | `10.20.36.1` | `10.20.36.2` | `10.20.36.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **50** | `VOICE` | `10.20.40.0/23` | 510 | `10.20.40.1` | `10.20.40.2` | `10.20.40.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **60** | `GUEST` | `10.20.42.0/23` | 510 | `10.20.42.1` | `10.20.42.2` | `10.20.42.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **99** | `MANAGEMENT` | `10.20.44.0/24` | 254 | `10.20.44.1` | `10.20.44.2` | `10.20.44.3` *(Act)* | Tĩnh (`ACC-SW01 .11`) |

### 2.3. Trung Tâm Logistics Đà Nẵng (Da Nang Branch — Block `10.30.0.0/16`)

| VLAN | Tên VLAN | Subnet CIDR | Usable Hosts | Virtual GW (`.1`) | Core-01 (`.2`) | Core-02 (`.3`) | DHCP Relay / Static |
|---:|---|---|---:|---|---|---|---|
| **70** | `IOT_WAREHOUSE` | `10.30.0.0/18` | **16,382** | `10.30.0.1` | `10.30.0.2` *(Act)* | `10.30.0.3` | Relay $\rightarrow$ `10.10.32.10` |
| **30** | `LOGISTICS_OPS` | `10.30.64.0/20` | 4,094 | `10.30.64.1` | `10.30.64.2` | `10.30.64.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **80** | `SERVER_WMS` | `10.30.80.0/22` | 1,022 | `10.30.80.1` | `10.30.80.2` | `10.30.80.3` *(Act)* | Tĩnh (WMS Database & Broker) |
| **50** | `VOICE` | `10.30.84.0/23` | 510 | `10.30.84.1` | `10.30.84.2` | `10.30.84.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **60** | `GUEST` | `10.30.86.0/23` | 510 | `10.30.86.1` | `10.30.86.2` | `10.30.86.3` *(Act)* | Relay $\rightarrow$ `10.10.32.10` |
| **99** | `MANAGEMENT` | `10.30.88.0/24` | 254 | `10.30.88.1` | `10.30.88.2` | `10.30.88.3` *(Act)* | Tĩnh (`ACC-SW01 .11`) |

---

## 3. Bảng Phân Bổ WAN, Data Center & Dual-Cloud Overlay Links

### 3.1. ISP, IXP & Internal L3 P2P Links (`10.255.0.0/16` & `2001:db8:ffff::/48`)

| Phân Đoạn | IPv4 `/30` | IPv6 RFC 6164 `/127` | Giao Thức |
|---|---|---|---|
| **HCMC $\leftrightarrow$ ISP-A / ISP-B** | `10.255.1.0/30` / `10.255.1.4/30` | `2001:db8:ffff:1::/127` / `:11::/127` | eBGP (`AS 65010` $\leftrightarrow$ `65101/65102`) |
| **Hanoi $\leftrightarrow$ ISP-A / ISP-B** | `10.255.2.0/30` / `10.255.2.4/30` | `2001:db8:ffff:2::/127` / `:12::/127` | eBGP (`AS 65020` $\leftrightarrow$ `65101/65102`) |
| **Da Nang $\leftrightarrow$ ISP-A / ISP-B** | `10.255.3.0/30` / `10.255.3.4/30` | `2001:db8:ffff:3::/127` / `:13::/127` | eBGP (`AS 65030` $\leftrightarrow$ `65101/65102`) |
| **ISP-A $\leftrightarrow$ ISP-B (IXP)** | `10.255.100.0/30` | `2001:db8:ffff:100::/127` | Inter-ISP eBGP (`65101` $\leftrightarrow$ `65102`) |
| **HCMC Core 1/2 $\leftrightarrow$ Edge** | `10.255.10.0/30` / `10.255.10.4/30` | `2001:db8:ffff:101::/127` / `:102::/127` | OSPFv2 / OSPFv3 Area 0 (`P2P`) |
| **HCMC Core 1/2 $\leftrightarrow$ DC Spine** | `10.255.11.0/30` / `10.255.11.4/30` | `2001:db8:ffff:110::0/127` / `::2/127` | OSPFv2 / OSPFv3 Area 0 (`P2P`) |
| **HCMC DC Spine $\leftrightarrow$ DC Leaf** | `10.255.12.0/30` | `2001:db8:ffff:120::/127` | OSPFv2 / OSPFv3 Area 0 (`P2P`) |
| **Hanoi Core 1/2 $\leftrightarrow$ Edge** | `10.255.20.0/30` / `10.255.20.4/30` | `2001:db8:ffff:201::/127` / `:202::/127` | OSPFv2 / OSPFv3 Area 0 (`P2P`) |
| **Da Nang Core 1/2 $\leftrightarrow$ Edge** | `10.255.30.0/30` / `10.255.30.4/30` | `2001:db8:ffff:301::/127` / `:302::/127` | OSPFv2 / OSPFv3 Area 0 (`P2P`) |

### 3.2. GRE/IPsec Dual-Cloud Full-Mesh Overlay (`10.253.0.0/16` & `2001:db8:fffd::/48`)

| Tunnel ID | Cặp Kết Nối | Hầm Chính qua ISP-A (`LocPrf 200`) | Hầm Dự Phòng qua ISP-B (`LocPrf 120`) |
|---|---|---|---|
| **HCMC $\leftrightarrow$ Hanoi** | `AS 65010` $\leftrightarrow$ `65020` | `Tunnel12`: `10.253.12.0/30` / `2001:db8:fffd:12::/127` | `Tunnel112`: `10.253.112.0/30` / `2001:db8:fffd:112::/127` |
| **HCMC $\leftrightarrow$ Da Nang** | `AS 65010` $\leftrightarrow$ `65030` | `Tunnel13`: `10.253.13.0/30` / `2001:db8:fffd:13::/127` | `Tunnel113`: `10.253.113.0/30` / `2001:db8:fffd:113::/127` |
| **Hanoi $\leftrightarrow$ Da Nang** | `AS 65020` $\leftrightarrow$ `65030` | `Tunnel23`: `10.253.23.0/30` / `2001:db8:fffd:23::/127` | `Tunnel123`: `10.253.123.0/30` / `2001:db8:fffd:123::/127` |
