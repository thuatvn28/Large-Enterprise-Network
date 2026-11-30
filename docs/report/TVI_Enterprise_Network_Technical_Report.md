# TECHVIET INNOVATIONS (TVI)
# BÁO CÁO KỸ THUẬT THIẾT KẾ & TRIỂN KHAI HỆ THỐNG MẠNG DOANH NGHIỆP ĐA VÙNG
## Advanced Enterprise Network Design & Implementation — Technical Explanation Report

**Dự án:** Thiết Kế & Triển Khai Hạ Tầng Mạng Doanh Nghiệp Thế Hệ Mới Đa Chi Nhánh (TVI Enterprise Network)  
**Tổ chức:** TechViet Innovations Corporation (TP. Hồ Chí Minh – Hà Nội – Đà Nẵng)  
**Nhóm thực hiện:** Nhóm Kỹ sư Kiến trúc & Tự động hóa Hạ tầng Mạng TVI  
**Ngày hoàn thiện:** 30/11/2026  
**Phạm vi sản phẩm:** 20 node GNS3 / 32 liên kết (`TVI-Lab.gns3`), 17 bộ `startup-config` hợp nhất & 38 file cấu hình phân pha (`configurations/`), 46 dải IPv4 + 6 khối IPv6 kiểm định 0% chồng lấn, hệ thống Python Netmiko IaC idempotent (`automation/`), và 30/30 bài kiểm tra tự động đạt chuẩn (`testing/`).

---

## MỤC LỤC
1. [Tóm Tắt Điều Hành & Đối Chiếu Bài Toán Doanh Nghiệp (Executive Summary)](#1-tóm-tắt-điều-hành--đối-chiếu-bài-toán-doanh-nghiệp-executive-summary)
2. [Bối Cảnh Doanh Nghiệp, 5 Nhóm Người Dùng & Mục Tiêu Quy Mô 2030](#2-bối-cảnh-doanh-nghiệp-5-nhóm-người-dùng--mục-tiêu-quy-mô-2030)
3. [Kiến Trúc Mạng Tổng Thể, Phân Tầng & Sơ Đồ Topology (Logical & Physical)](#3-kiến-trúc-mạng-tổng-thể-phân-tầng--sơ-đồ-topology-logical--physical)
4. [Chiến Lược Quy Hoạch Địa Chỉ IPv4 VLSM, IPv6 Phân Cấp & Dịch Vụ Tập Trung](#4-chiến-lược-quy-hoạch-địa-chỉ-ipv4-vlsm-ipv6-phân-cấp--dịch-vụ-tập-trung)
5. [Hạ Tầng Chuyển Mạch Lớp 2, LACP, Rapid-PVST+ & Dự Phòng Gateway HSRPv2 Dual-Stack](#5-hạ-tầng-chuyển-mạch-lớp-2-lacp-rapid-pvst--dự-phòng-gateway-hsrpv2-dual-stack)
6. [Data Center Spine–Leaf Fabric & Định Tuyến Nội Bộ Underlay (OSPFv2 / OSPFv3)](#6-data-center-spineleaf-fabric--định-tuyến-nội-bộ-underlay-ospfv2--ospfv3)
7. [Định Tuyến Biên Đa Nhà Mạng (Dual-ISP eBGP + IXP) & Tự Động Chuyển Mạch IP SLA/EEM](#7-định-tuyến-biên-đa-nhà-mạng-dual-isp-ebgp--ixp--tự-động-chuyển-mạch-ip-slaeem)
8. [Mạng Overlay Đa Đám Mây Chịu Lỗi (Dual-Cloud Full-Mesh GRE/IPsec + MP-BGP)](#8-mạng-overlay-đa-đám-mây-chịu-lỗi-dual-cloud-full-mesh-greipsec--mp-bgp)
9. [An Ninh Phân Vùng Chiều Sâu, NAT/PAT Đa Hướng & Chất Lượng Dịch Vụ (QoS LLQ)](#9-an-ninh-phân-vùng-chiều-sâu-natpat-đa-hướng--chất-lượng-dịch-vụ-qos-llq)
10. [Tự Động Hóa Hạ Tầng Mạng (Python Netmiko IaC) & Quản Trị Cấu Hình](#10-tự-động-hóa-hạ-tầng-mạng-python-netmiko-iac--quản-trị-cấu-hình)
11. [Kiểm Định Hệ Thống, Kịch Bản Failover & Quy Trình Thu Thập Bằng Chứng GNS3](#11-kiểm-định-hệ-thống-kịch-bản-failover--quy-trình-thu-thập-bằng-chứng-gns3)
12. [Đối Chiếu Khoảng Trống Giả Lập (Gap Analysis) & Lộ Trình Sản Xuất 2030](#12-đối-chiếu-khoảng-trống-giả-lập-gap-analysis--lộ-trình-sản-xuất-2030)
13. [Thách Thức Kỹ Thuật Thực Tế & Giải Pháp Xử Lý Triệt Để (Challenges & Solutions)](#13-thách-thức-kỹ-thuật-thực-tế--giải-pháp-xử-lý-triệt-để-challenges--solutions)

---

## 1. TÓM TẮT ĐIỀU HÀNH & ĐỐI CHIẾU BÀI TOÁN DOANH NGHIỆP (EXECUTIVE SUMMARY)

**TechViet Innovations (TVI)** đang thực hiện chuyển đổi số toàn diện trên ba trung tâm chiến lược: **Trụ sở chính & Data Center tại TP. Hồ Chí Minh** (2.000+ nhân sự, trung tâm dữ liệu tập trung), **Phân viện R&D & AI tại Hà Nội** (1.500+ kỹ sư, cụm tính toán hiệu năng cao) và **Trung tâm Logistics Thông minh tại Đà Nẵng** (500+ nhân sự điều hành và 16.000+ cảm biến IoT, RFID, xe tự hành AGV). Mô hình mạng phẳng (flat LAN) kết hợp WAN Hub-and-Spoke truyền thống trước đây gây ra ba điểm nghẽn chí mạng: **(1)** độ trễ cao khi toàn bộ lưu lượng Cloud/SaaS chi nhánh phải vòng về TP.HCM (hairpinning), **(2)** bão quảng bá (broadcast storms) và điểm lỗi đơn (SPOF) tại tầng phân phối, và **(3)** nguy cơ lây lan mã độc ngang (lateral movement) do thiếu phân tách giữa mạng Khách, IoT kho vận và mạng Tài chính/R&D.

### Định hướng Kiến trúc Giải pháp
Thiết kế mới chuyển đổi hạ tầng TVI sang kiến trúc **Phân tầng Mô-đun Đa Vùng Chịu Lỗi Cao (99,99% Uptime)**:
- **Direct Internet Breakout & Dual-Cloud WAN Overlay:** Mỗi site kết nối đồng thời hai nhà mạng độc lập (`ISP-A AS 65101` và `ISP-B AS 65102`) để thoát lưu lượng SaaS trực tiếp tại biên qua Dual-ISP PAT, đồng thời duy trì **6 đường hầm GRE/IPsec Full-Mesh kép** (3 hầm chính `Tunnel12/13/23` qua ISP-A ưu tiên `LocPrf 200` và 3 hầm dự phòng `Tunnel112/113/123` qua ISP-B `LocPrf 120`), bảo đảm **cả Internet lẫn VPN nội bộ và DHCP/DNS tập trung đều không gián đoạn khi đứt hoàn toàn một nhà mạng**.
- **Active/Active Per-VLAN Core & Dual-Stack HSRPv2 có Object Tracking:** Cặp Core Switch tại mỗi site liên kết qua `LACP Po1`, chia tải đồng bộ giữa `Rapid-PVST+ Root Primary` và `HSRPv2 Active` (tách riêng Group `V` cho IPv4 và `100+V` cho IPv6), kết hợp theo dõi đường lên (`track 10 interface Gi0/0`) và phiên OSPF dự phòng ngang qua `VLAN 99` để triệt tiêu hoàn toàn nguy cơ blackhole lưu lượng.
- **Bảo mật Zero-Trust Nội Khu & Hạ tầng Khả lập trình (IaC):** Cô lập tuyệt đối Guest/IoT bằng ACL theo ngữ cảnh từng chi nhánh (cho phép IoT kho Đà Nẵng giao tiếp độ trễ cực thấp với máy chủ `SERVER_WMS` nội bộ lẫn Data Center HQ), kết hợp DHCP Snooping, Dynamic ARP Inspection (DAI), Port Security và bộ công cụ Python Netmiko tự động hóa 100% có kiểm tra tính bất biến (Idempotency).

### Ma trận Đối chiếu Yêu cầu Kinh doanh $\rightarrow$ Giải pháp Kỹ thuật
| Thách thức Kinh doanh TVI | Nguyên nhân Hạ tầng Cũ | Giải pháp Kiến trúc Mới | Chỉ số Kiểm định Đạt được |
|---|---|---|---|
| **Độ trễ ứng dụng Cloud/SaaS & đứt kết nối liên chi nhánh** | Backhaul toàn bộ qua HQ; chỉ có 1 đường WAN | Dual-ISP eBGP + IP SLA/EEM + Cặp hầm GRE/IPsec chính/phụ (`MTU 1400`, `MSS 1360`) | Chuyển mạch tự động sang ISP-B + Tunnel phụ sau **~9–11s** (thay vì 180s BGP Hold) |
| **Bão Broadcast & gián đoạn khi lỗi Switch lõi** | Mạng phẳng L2, không đồng bộ STP/FHRP | 10 VLAN chuẩn, LACP `Po1`, HSRPv2 tách Group v4/v6 + `Track 10`, OSPF P2P | `validate_phase2_configs.py`: **100% PASS** trên toàn bộ 11 Switch |
| **Lộ lọt dữ liệu từ Guest Wi-Fi & 16k+ thiết bị IoT** | Bảo mật chỉ đặt ở biên (Perimeter-only) | `ACL-GUEST-IN`, `ACL-IOT-IN` theo site, DHCP Snooping, DAI, Port-Security, SSHv2 VTY | `validate_phase4_configs.py`: **60/60 checks PASS**, 0 mật khẩu plaintext |
| **Nghẽn cổ chai thoại VoIP & hội nghị truyền hình** | FIFO Best-Effort trên cổng WAN | MQC `PM-WAN-EDGE-QOS` (LLQ `EF 20%`, Video `AF31 30%`, Signal `CS3 5%`) + `qos pre-classify` | Phân loại chính xác gói thoại trước khi đóng gói mã hóa IPsec ESP |
| **Cấu hình CLI thủ công dễ sai sót khi mở rộng** | Vận hành từng thiết bị rời rạc | Python Netmiko `auto_provision.py` (Idempotent + Named AAA) & `backup_configs.py` | Quản lý tập trung **14 node mạng** qua `inventory.yaml`, tự động bỏ qua cấu hình trùng |

---

## 2. BỐI CẢNH DOANH NGHIỆP, 5 NHÓM NGƯỜI DÙNG & MỤC TIÊU QUY MÔ 2030

### 2.1. Quy mô Điểm Kết Nối và Định danh BGP Từng Khu Vực
| Khu vực Địa lý | Vai trò & BGP ASN | Quy mô Hiện tại | Dự phóng 2030 | Đặc tả Kỹ thuật Trọng tâm |
|---|---|---|---|---|
| **TP. Hồ Chí Minh (HQ)** | Trụ sở chính & DC (`AS 65010`) | 2.000+ users, 1.000+ DC servers | 5.000+ users | L3 Spine–Leaf Fabric, dịch vụ tập trung DHCP (`10.10.32.10`) & DNS/NTP (`10.10.32.11`) |
| **Hà Nội (R&D Campus)** | Trung tâm R&D & AI (`AS 65020`) | 1.500+ kỹ sư, AI Compute | 3.500+ kỹ sư | Subnet `/19` (8.190 hosts), thông lượng Đông–Tây cao vào cụm `SERVER_AI` (`10.20.32.0/22`) |
| **Đà Nẵng (Logistics)** | Kho thông minh & IoT (`AS 65030`) | 500+ nhân sự, 16.000+ IoT | 1.500+ staff, 30k+ IoT | Subnet `/18` (16.382 hosts) cho AGV/RFID; kết nối trực tiếp `SERVER_WMS` (`10.30.80.0/22`) |

### 2.2. Thiết kế Đáp ứng 5 Nhóm Người Dùng Mục Tiêu
1. **Executives & Finance (`VLAN 10` – TP.HCM):** Phân vùng riêng `10.10.48.0/24` (`2001:db8:10:10::/64`), Port-Security khóa cứng MAC sticky, toàn bộ lưu lượng liên chi nhánh đi qua hầm IPsec `ESP-AES-256` + `SHA-256`.
2. **R&D Engineers (`VLAN 20`, `VLAN 80` – Hà Nội):** Cấp khối `/19` phục vụ máy trạm và lab container; truy cập thẳng cụm AI nội bộ qua Core L3 1 hop và đồng bộ kho mã nguồn với DC TP.HCM qua `Tunnel12` / `Tunnel112`.
3. **Logistics & Warehouse Operations (`VLAN 30`, `VLAN 70`, `VLAN 80` – Đà Nẵng):** Tách biệt nhân sự điều hành (`VLAN 30`) khỏi 16.382 đầu cuối cảm biến/AGV (`VLAN 70`). Đặc biệt, `ACL-IOT-IN` tại Đà Nẵng mở luồng MQTT (`1883/8883`) và HTTPS (`443`) trực tiếp về cả máy chủ **WMS nội bộ Đà Nẵng (`10.30.80.0/22`)** lẫn **Data Center HQ (`10.10.32.0/22`)**, đảm bảo độ trễ nội bộ dưới 2 ms cho xe tự hành AGV đồng thời cấm tuyệt đối IoT truy cập Internet hay mạng nhân viên.
4. **Remote Workforce (Nhân sự làm việc kết hợp từ xa):** Thiết kế kiến trúc đích tích hợp **SASE / ZTNA Cloud Broker** xác thực theo danh tính và ngữ cảnh thiết bị (trình bày chi tiết tại Mục 12 do giới hạn image Cisco vIOS trong GNS3).
5. **Guests & Visitors (`VLAN 60` – Cả 3 site):** Cổng Wi-Fi AP chỉ cho phép cấp IP động, phân giải DNS tới máy chủ chỉ định (`8.8.8.8`, `1.1.1.1`, `10.10.32.11`) và đi thẳng ra Internet qua PAT; chặn triệt để mọi kết nối vào không gian `10.0.0.0/8` và `2001:db8::/32` nội bộ.

---

## 3. KIẾN TRÚC MẠNG TỔNG THỂ, PHÂN TẦNG & SƠ ĐỒ TOPOLOGY (LOGICAL & PHYSICAL)

Kiến trúc tách bạch ba mặt phẳng: **(1) Campus Access–Core L2/FHRP**, **(2) Site Internal L3 Underlay (OSPFv2/OSPFv3 Area 0)**, và **(3) Multi-Homed WAN & Dual-Cloud IPsec Overlay (MP-eBGP)**.

### 3.1. Sơ đồ Kiến trúc Định tuyến & Phân vùng Logic (Logical Topology)
![TVI Logical Topology](../02-network-design/logical-topology.svg)

### 3.2. Sơ đồ Đấu nối Vật lý & Ánh xạ Cổng GNS3 (Physical Wiring — 20 Nodes / 32 Links)
![TVI Physical Topology](../02-network-design/physical-topology.svg)

> [!IMPORTANT]
> **Chuẩn hóa phần cứng ảo Cisco `vIOS-L2` trong GNS3:** Image `vios_l2` tổ chức 16 card mạng PCI thành **4 slot $\times$ 4 cổng (`Gi0/0..3`, `Gi1/0..3`, `Gi2/0..3`, `Gi3/0..3`)**. Dự án đã chuẩn hóa tham số `"port_name_format": "GigabitEthernet{1}/{0}"` với `"port_segment_size": 4` trong `TVI-Lab.gns3` và cấu hình Access/Core Switch khớp 100% với sơ đồ chân phần cứng thật, loại bỏ hoàn toàn lỗi lệch cổng hoặc khai báo cổng `Gi0/4..24` không tồn tại.

### 3.3. Đánh giá Tính Dự Phòng & Điểm Lỗi Đơn (SPOF) trong Mô Hình Lab
- **Các tầng đã triệt tiêu hoàn toàn SPOF:** Cặp Core/Distribution Switch tại cả 3 site (`CORE-SW01/02`), bó mạch liên kết `LACP Po1`, cổng mặc định `HSRPv2` (kèm `Track 10`), đường trục lên Data Center Spine (`ECMP 2x /30`), kết nối Internet hai nhà mạng (`ISP-A` / `ISP-B` có liên kết ngang `IXP 10.255.100.0/30`), và **mạng Overlay VPN kép** (`Tunnel12/13/23` trên ISP-A + `Tunnel112/113/123` trên ISP-B).
- **Giới hạn quy mô node trong GNS3 (20 nodes / ~14,7 GB RAM):** Để vận hành ổn định trên máy trạm RAM 16–32 GB, mỗi site mô phỏng đại diện `01 WAN Edge Router`, `01 Access Switch`, cụm DC HQ dùng `01 Spine + 01 Leaf` và `01 HQ-SERVICES-SRV01`. Trong triển khai sản xuất (Production), các vị trí này được nhân đôi theo cặp Active/Standby (Dual Edge VRRP/BGP, Dual Spine, Dual-homed Server NIC Teaming và DHCP Failover Split-Scope 80/20).

---

## 4. CHIẾN LƯỢC QUY HOẠCH ĐỊA CHỈ IPv4 VLSM, IPv6 PHÂN CẤP & DỊCH VỤ TẬP TRUNG

Toàn bộ 46 dải mạng IPv4 và 6 khối IPv6 được kiểm tra tự động bằng `validate_ip_plan.py` (**0% chồng lấn**) và xuất tự động ra hai bảng tính [ipv4-subnetting.xlsx](../03-ip-addressing/ipv4-subnetting.xlsx) và [ipv6-addressing.xlsx](../03-ip-addressing/ipv6-addressing.xlsx).

### 4.1. Quy hoạch Tổng hợp Tuyến (Route Summarization) & Dự phóng Dung lượng
- **Khối Site LAN (`/16`):** `10.10.0.0/16` (TP.HCM), `10.20.0.0/16` (Hà Nội), `10.30.0.0/16` (Đà Nẵng) — cho phép mỗi Edge Router tóm tắt toàn bộ 6–7 VLAN nội khu thành **01 route `/16` duy nhất** thông qua `aggregate-address ... summary-only`.
- **Khối Hạ tầng Độc lập:** `10.253.0.0/16` (6 đường hầm GRE/IPsec `/30`), `10.254.0.0/16` (Loopback định danh & quản trị thiết bị: `.10.0/24` HQ, `.20.0/24` HN, `.30.0/24` ĐN), `10.255.0.0/16` (16 liên kết P2P `/30` WAN, IXP, Core–Edge và DC).

| Site | VLAN | Tên Chuẩn | IPv4 CIDR | Usable Hosts | IPv6 `/64` Prefix | HSRP VIP (v4 / v6) | Active Core |
|---|---:|---|---|---:|---|---|---|
| **HCMC HQ** | 40 | `CORP_USERS` | `10.10.0.0/19` | 8.190 | `2001:db8:10:40::/64` | `.1` / `FE80::40:1` (`::1`) | `CORE-SW01` |
| | 80 | `SERVER_DC` | `10.10.32.0/22` | 1.022 | `2001:db8:10:80::/64` | `.1` / `FE80::80:1` (`::1`) | `CORE-SW01` |
| | 70 | `IOT` | `10.10.36.0/22` | 1.022 | `2001:db8:10:70::/64` | `.1` / `FE80::70:1` (`::1`) | `CORE-SW02` |
| | 50 | `VOICE` | `10.10.40.0/23` | 510 | `2001:db8:10:50::/64` | `.1` / `FE80::50:1` (`::1`) | `CORE-SW02` |
| | 60 | `GUEST` | `10.10.42.0/23` | 510 | `2001:db8:10:60::/64` | `.1` / `FE80::60:1` (`::1`) | `CORE-SW01` |
| | 99 | `MANAGEMENT` | `10.10.44.0/24` | 254 | `2001:db8:10:99::/64` | `.1` / `FE80::99:1` (`::1`) | `CORE-SW02` |
| | 10 | `EXEC_FINANCE`| `10.10.48.0/24` | 254 | `2001:db8:10:10::/64` | `.1` / `FE80::10:1` (`::1`) | `CORE-SW01` |
| **Hà Nội** | 20 | `RND_ENG` | `10.20.0.0/19` | 8.190 | `2001:db8:20:20::/64` | `.1` / `FE80::20:1` (`::1`) | `CORE-SW01` |
| | 80 | `SERVER_AI` | `10.20.32.0/22` | 1.022 | `2001:db8:20:80::/64` | `.1` / `FE80::80:1` (`::1`) | `CORE-SW01` |
| | 70 | `IOT` | `10.20.36.0/22` | 1.022 | `2001:db8:20:70::/64` | `.1` / `FE80::70:1` (`::1`) | `CORE-SW02` |
| | 50 | `VOICE` | `10.20.40.0/23` | 510 | `2001:db8:20:50::/64` | `.1` / `FE80::50:1` (`::1`) | `CORE-SW02` |
| | 60 | `GUEST` | `10.20.42.0/23` | 510 | `2001:db8:20:60::/64` | `.1` / `FE80::60:1` (`::1`) | `CORE-SW02` |
| | 99 | `MANAGEMENT` | `10.20.44.0/24` | 254 | `2001:db8:20:99::/64` | `.1` / `FE80::99:1` (`::1`) | `CORE-SW02` |
| **Đà Nẵng** | 70 | `IOT_WH` | `10.30.0.0/18` | **16.382**| `2001:db8:30:70::/64` | `.1` / `FE80::70:1` (`::1`) | `CORE-SW01` |
| | 30 | `LOGISTICS` | `10.30.64.0/20` | 4.094 | `2001:db8:30:30::/64` | `.1` / `FE80::30:1` (`::1`) | `CORE-SW02` |
| | 80 | `SERVER_WMS` | `10.30.80.0/22` | 1.022 | `2001:db8:30:80::/64` | `.1` / `FE80::80:1` (`::1`) | `CORE-SW02` |
| | 50 | `VOICE` | `10.30.84.0/23` | 510 | `2001:db8:30:50::/64` | `.1` / `FE80::50:1` (`::1`) | `CORE-SW02` |
| | 60 | `GUEST` | `10.30.86.0/23` | 510 | `2001:db8:30:60::/64` | `.1` / `FE80::60:1` (`::1`) | `CORE-SW02` |
| | 99 | `MANAGEMENT` | `10.30.88.0/24` | 254 | `2001:db8:30:99::/64` | `.1` / `FE80::99:1` (`::1`) | `CORE-SW02` |

### 4.2. Chuẩn hóa IPv6 RFC 6164 (`/127`) & Dịch Vụ DHCP/DNS/NTP Tập Trung
- **Liên kết P2P IPv6 nhất quán `/127`:** Toàn bộ liên kết điểm-nối-điểm (ISP WAN `2001:db8:ffff:1..13::/127`, IXP `:100::/127`, Core–Edge `:101..302::/127`, DC Spine–Leaf `:110..120::/127` và GRE/IPsec Overlay `2001:db8:fffd:12..123::/127`) đều sử dụng tiền tố **`/127` theo RFC 6164**, chống tấn công cạn kiệt bảng Neighbor Discovery (ND Exhaustion).
- **Máy chủ Dịch vụ Tập trung (`HQ-SERVICES-SRV01` – `vIOS-L3`):** Đấu nối vào `HCMC-CORE-SW01 Gi1/1` (`VLAN 80`), mang địa chỉ chính `10.10.32.10/22` (DHCP Server quản lý 13 VLSM Pools cho cả 3 site, loại trừ dải tĩnh `.1–.99`, cấp Option 150 TFTP cho IP Phone `VLAN 50`) và địa chỉ phụ `10.10.32.11/22` chạy **Authoritative DNS (`ip dns server`)** + **NTP Stratum 3 (`ntp master 3`)**. Tuyến mặc định `ip route 0.0.0.0 0.0.0.0 10.10.32.1` đảm bảo phản hồi gói `DHCP Offer/Ack` xuyên qua hầm IPsec về các SVI cấu hình `ip helper-address 10.10.32.10` tại Hà Nội và Đà Nẵng.

---

## 5. HẠ TẦNG CHUYỂN MẠCH LỚP 2, LACP, RAPID-PVST+ & DỰ PHÒNG GATEWAY HSRPv2 DUAL-STACK

1. **Gộp kênh LACP 802.3ad (`Port-channel1`):** Hai cổng `Gi0/1` và `Gi0/2` giữa cặp Core Switch tại mỗi site chạy `channel-group 1 mode active`, giới hạn tường minh danh sách VLAN cho phép (`switchport trunk allowed vlan ...`, cấm tuyệt đối `allowed vlan all`).
2. **Thiết kế HSRPv2 Dual-Stack Chuẩn Cisco IOS (Tách Group `V` và `100+V`):**
   - Trên Cisco IOS, một HSRP Group không thể mang đồng thời địa chỉ IPv4 và IPv6, đồng thời IPv6 HSRP bắt buộc phải khởi tạo bằng địa chỉ Link-Local để phát quảng bá Router Advertisement (RA).
   - Thiết kế sử dụng **Group `V` cho IPv4** (`standby V ip 10.x.y.1`) và **Group `100+V` cho IPv6** (`standby 100+V ipv6 FE80::V:1` kèm GUA `2001:db8:site:V::1/64`), bật `preempt` trên **cả thiết bị Active (`priority 110`) lẫn Standby (`priority 100`)**.
3. **Chống Blackhole bằng Object Tracking (`Track 10`) & Đồng bộ STP Root:**
   - Mỗi Core Switch theo dõi trạng thái đường lên Edge Router (`track 10 interface GigabitEthernet0/0 line-protocol`) và gắn `standby <grp> track 10 decrement 20` cho các VLAN mà nó nắm quyền Active. Khi đứt `Gi0/0`, độ ưu tiên giảm từ `110` xuống `90 < 100`, kích hoạt `CORE-SW02` (có `preempt`) chiếm quyền Active ngay lập tức.
   - Danh sách VLAN `spanning-tree vlan ... root primary` trùng khớp 100% với danh sách VLAN HSRP Active trên từng Core Switch, đảm bảo lưu lượng L2 lên Default Gateway luôn đi thẳng 1 hop không vòng qua `Po1`.

---

## 6. DATA CENTER SPINE–LEAF FABRIC & ĐỊNH TUYẾN NỘI BỘ UNDERLAY (OSPFv2 / OSPFv3)

- **L3 Spine–Leaf tại HQ:** `HCMC-DC-SPINE01` (`10.254.10.4`) kết nối ECMP hai đường L3 `/30` (`Gi0/1`, `Gi0/2`) tới `HCMC-CORE-SW01/02` (`Gi1/0`) và kết nối xuống `HCMC-DC-LEAF01` (`10.254.10.5`) qua `Gi0/0` (`10.255.12.0/30`), loại bỏ hoàn toàn độ trễ khóa cổng của STP trong vùng máy chủ.
- **Đồng bộ tuyệt đối Kiểu mạng OSPF (`point-to-point`) & Kích hoạt IPv6 (`ipv6 enable`):**
  - Toàn bộ liên kết L3 giữa Edge Router (`Gi0/0`, `Gi0/3`), Core Switch (`Gi0/0`, `Gi1/0`) và DC Spine/Leaf (`Gi0/0..2`) đều khai báo đồng bộ **`ip ospf network point-to-point`** và **`ipv6 ospf network point-to-point`** kèm **`ipv6 enable`**, triệt tiêu lỗi lệch LSA Type 1 / Type 2 (khiến SPF không nạp route dù neighbor lên `FULL`) và bỏ qua 40 giây bầu chọn DR/BDR.
- **Đường vòng OSPF Liên-Core Dự phòng trên `Vlan99`:** Bên cạnh `passive-interface default` trên toàn bộ các VLAN người dùng, cặp Core Switch mở `no passive-interface Vlan99` qua bó mạch `Po1` để duy trì đường định tuyến dự phòng nội bộ ngay cả trong tích tắc chuyển giao HSRP khi đứt cáp lên Edge.

---

## 7. ĐỊNH TUYẾN BIÊN ĐA NHÀ MẠNG (DUAL-ISP eBGP + IXP) & TỰ ĐỘNG CHUYỂN MẠCH IP SLA/EEM

- **Chính sách Định tuyến eBGP Đa hướng:**
  - Tại mỗi site, Edge Router thiết lập phiên eBGP Dual-Stack (IPv4 + IPv6 `/127`) với `ISP-A (AS 65101)` trên `Gi0/1` (gán `RM-ISP-A-IN`: **`local-preference 150`**) và `ISP-B (AS 65102)` trên `Gi0/2` (`RM-ISP-B-IN`: **`local-preference 100`**).
  - Hai nhà mạng `ISP-A` và `ISP-B` kết nối ngang qua cổng IXP `Gi0/0` (`10.255.100.0/30`) và quảng bá địa chỉ kiểm thử Internet Anycast `8.8.8.8/32` (`2001:4860:4860::8888/128`) cùng `1.1.1.1/32` (`2606:4700:4700::1111/128`), cho phép máy trạm kiểm chứng thực tế NAT/PAT đầu-cuối.
  - Bộ lọc `PL-DEFAULT-ONLY` chiều vào từ ISP chỉ chấp nhận tuyến mặc định `0.0.0.0/0` và các IP kiểm thử công cộng, ngăn chặn tuyệt đối việc học ngược các prefix nội bộ `10.x.0.0/16` không mã hóa qua đám mây ISP.
- **Chuyển mạch nhanh Sub-12s bằng IP SLA + Object Tracking + EEM:**
  - `ip sla 1` gửi gói thăm dò ICMP mỗi 3 giây (`frequency 3`, `timeout 1000`) tới next-hop ISP-A (`10.255.x.2`), gắn với `track 1 ip sla 1 reachability` (`delay down 6 up 9`).
  - Khi ISP-A mất kết nối kéo dài quá ~9 giây (kể cả lỗi "blackhole mềm" không tắt sóng vật lý), applet **`EEM-ISPA-FAIL`** tự động hạ `local-preference` của `RM-ISP-A-IN` xuống `50` và chạy **`clear ip bgp 10.255.x.2 soft in`** (nhờ bật `soft-reconfiguration inbound`, phiên BGP được làm mới mềm dưới 2 giây mà không gây giật kết nối TCP). Khi ISP-A phục hồi ổn định sau 9 giây, **`EEM-ISPA-RESTORE`** khôi phục `local-preference 150`.

---

## 8. MẠNG OVERLAY ĐA ĐÁM MÂY CHỊU LỖI (DUAL-CLOUD FULL-MESH GRE/IPSEC + MP-BGP)

Khắc phục triệt để nhược điểm của thiết kế chỉ gắn hầm VPN vào một nhà mạng duy nhất, hạ tầng TVI triển khai **kiến trúc Dual-Cloud Full-Mesh GRE over IPsec (6 đường hầm điểm-nối-điểm)**:

| Cặp Kết Nối Liên Vùng | Hầm Chính qua ISP-A (`LocPrf 200`) | Hầm Dự Phòng qua ISP-B (`LocPrf 120`) | Chính sách Bảo mật & Tối ưu Gói tin |
|---|---|---|---|
| **TP.HCM $\leftrightarrow$ Hà Nội** | `Tunnel12` (`10.253.12.0/30`, `fffd:12::/127`) | `Tunnel112` (`10.253.112.0/30`, `fffd:112::/127`) | IKEv2 `AES-CBC-256` / `SHA-256` / `DH Grp 14` |
| **TP.HCM $\leftrightarrow$ Đà Nẵng** | `Tunnel13` (`10.253.13.0/30`, `fffd:13::/127`) | `Tunnel113` (`10.253.113.0/30`, `fffd:113::/127`) | IPsec `ESP-AES-256` + `SHA256-HMAC` |
| **Hà Nội $\leftrightarrow$ Đà Nẵng** | `Tunnel23` (`10.253.23.0/30`, `fffd:23::/127`) | `Tunnel123` (`10.253.123.0/30`, `fffd:123::/127`) | `ip mtu 1400`, `tcp adjust-mss 1360`, `qos pre-classify` |

- **Khả năng sống sót 100% khi đứt ISP-A:** Khi cổng `Gi0/1` (ISP-A) tại bất kỳ chi nhánh nào bị tắt (`shutdown`), các hầm chính `Tunnel12/13/23` chuyển trạng thái Down và bảng định tuyến MP-eBGP lập tức chuyển lưu lượng liên chi nhánh (IPv4 `10.x.0.0/16`, dải quản trị Loopback `10.254.x.0/24` và IPv6 `2001:db8:x::/48`) sang các hầm dự phòng **`Tunnel112/113/123` trên nền ISP-B (`Gi0/2`)**.
- **Chống phân mảnh gói tin (Anti-Fragmentation):** Toàn bộ 6 giao diện Tunnel đặt cứng `ip mtu 1400`, `ipv6 mtu 1400`, `ip tcp adjust-mss 1360` và `ipv6 tcp adjust-mss 1340`, loại bỏ hoàn toàn hiện tượng cắt mảnh gói ESP trên đường truyền WAN.

---

## 9. AN NINH PHÂN VÙNG CHIỀU SÂU, NAT/PAT ĐA HƯỚNG & CHẤT LƯỢNG DỊCH VỤ (QOS LLQ)

### 9.1. Vi phân vùng Lưu lượng bằng Inter-VLAN ACL theo Ngữ cảnh Site
- **`ACL-GUEST-IN` & `TVI-GUEST-V6-IN` (SVI VLAN 60):** Chỉ cho phép DHCP, truy vấn DNS đích danh tới `10.10.32.11` / `8.8.8.8` / `1.1.1.1` (ngăn chặn hành vi lợi dụng cổng 53 để quét mạng nội bộ), cho phép ICMP Echo tới Default Gateway `.1`, từ chối toàn bộ dải `10.0.0.0/8` và `2001:db8::/32` trước khi mở Internet.
- **`ACL-IOT-IN` & `TVI-IOT-V6-IN` (SVI VLAN 70):** Khóa chặt mọi kết nối ngang sang VLAN nhân viên, tài chính, thoại và quản trị; chỉ mở đúng giao thức `MQTT (TCP 1883/8883)` và `HTTPS (TCP 443)` về **Data Center HQ (`10.10.32.0/22`)** và **cụm máy chủ nghiệp vụ nội khu** (`10.20.32.0/22` AI tại Hà Nội; `10.30.80.0/22` WMS tại Đà Nẵng).
- **Bảo mật Lớp 2 & Mặt phẳng Quản trị:** Bật **DHCP Snooping** và **Dynamic ARP Inspection (DAI)** trên các VLAN người dùng/khách/IoT (chỉ `trust` hai cổng Uplink `Gi0/1-2`), cấu hình **Port Security** (`maximum 3` cho cổng IP Phone kèm PC, `maximum 2` cho cổng cảm biến có dây, giữ mở cổng Wireless AP nhưng bật `BPDU Guard` & `Storm-Control 1%`), tắt HTTP/HTTPS server, kích hoạt SNMPv3 `priv` và khóa VTY SSHv2 bằng `ACL-MGMT-PROTECT` (chỉ nhận từ `VLAN 99` và khối `10.254.0.0/16`).

### 9.2. Dual-ISP NAT Overload & Miễn trừ VPN (NAT Exemption)
Trên cả 3 Edge Router, `ACL-NAT-PERMIT` đặt lệnh **`deny ip 10.<site>.0.0 0.0.255.255 10.0.0.0 0.255.255.255`** ở dòng đầu tiên để bảo toàn nguyên vẹn địa chỉ nguồn/đích cho mọi luồng liên chi nhánh đi vào hầm IPsec; sau đó cho phép PAT theo cổng ra thực tế thông qua hai route-map `RM-NAT-ISP-A` (`match interface Gi0/1`) và `RM-NAT-ISP-B` (`match interface Gi0/2`), đồng thời chặn `VLAN 70` (IoT) và `VLAN 99` (Management) đi ra Internet công cộng.

### 9.3. Chính sách QoS MQC (`PM-WAN-EDGE-QOS`) kết hợp `qos pre-classify`
- Gắn chính sách `PM-WAN-EDGE-QOS` chiều ra (`output`) trên cả hai cổng WAN `Gi0/1` và `Gi0/2` kết hợp bật **`qos pre-classify`** trên giao diện Tunnel và `crypto ipsec profile TVI-IPSEC-PROF` (cho phép bộ phân loại đọc header RTP/SIP gốc trước khi gói tin bị mã hóa thành ESP):
  - **`CM-VOICE` (`DSCP EF` / RTP `16384–32767` / Subnet `VLAN 50`):** Cấp hàng đợi ưu tiên tuyệt đối **LLQ `priority percent 20`** đảm bảo độ trễ và jitter tối thiểu cho thoại VoIP.
  - **`CM-SIGNAL` (`DSCP CS3` / SIP `5060–5061`):** Đảm bảo băng thông `bandwidth percent 5`.
  - **`CM-VIDEO` (`DSCP AF31` / UDP `50000–50050`):** Đảm bảo băng thông `bandwidth percent 30`.
  - **`class-default`:** Chia sẻ công bằng `fair-queue` cho dữ liệu thông thường.

---

## 10. TỰ ĐỘNG HÓA HẠ TẦNG MẠNG (PYTHON NETMIKO IAC) & QUẢN TRỊ CẤU HÌNH

Hệ thống tự động hóa tại `automation/` đáp ứng nghiêm ngặt 100% tiêu chí Step 9 của đề bài:
1. **Quản lý Inventory tập trung & Không lưu mật khẩu cứng ([inventory.yaml](../../automation/inventory/inventory.yaml)):** Định nghĩa đầy đủ **14 thiết bị mạng doanh nghiệp** (3 WAN Edge qua `Loopback0 10.254.x.1` được quảng bá an toàn qua BGP Overlay, 6 Core Switch, 3 Access Switch, 2 DC Spine/Leaf). Toàn bộ thông tin xác thực đọc từ biến môi trường (`TVI_NET_USER`, `TVI_NET_PASS`, `TVI_NET_SECRET`) hoặc nhập ẩn qua `getpass()`.
2. **Động cơ Provisioning Bất biến — Idempotent ([auto_provision.py](../../automation/scripts/auto_provision.py)):**
   - Tự động chụp `show running-config` và `show ip interface brief` trước (`PRE`) và sau (`POST`) thay đổi vào `automation/backups/` (kèm hàm `mask_sensitive_data()` tự động che mọi chuỗi mật khẩu/secret/PSK thành `********`).
   - **Kiểm tra Idempotency tầng ứng dụng (`filter_missing_commands`):** Phân tích cấu hình đang chạy của từng thiết bị và **chỉ đẩy những khối lệnh còn thiếu**; nếu thiết bị đã đạt chuẩn, script ghi nhận `[IDEMPOTENT-SKIP] Device already compliant — 0 changes needed` vào `automation/logs/automation.log` mà không đẩy lại lệnh dư thừa.
   - **AAA An toàn cho Môi trường Lab:** Khởi tạo danh sách xác thực đặt tên riêng `aaa authentication login TVI-VTY-AUTH local` chỉ gắn vào `line vty 0 15`, bảo vệ cổng `Console 0` của GNS3 không bao giờ bị khóa ngoài ý muốn.
   - Xử lý ngoại lệ độc lập trên từng thiết bị (`NetmikoTimeoutException`, `NetmikoAuthenticationException`), đảm bảo một node mất kết nối không làm dừng toàn bộ tiến trình.
3. **Sao lưu Tự động qua SSH & Nạp Cấu hình Zero-Touch:**
   - [backup_configs.py](../../automation/scripts/backup_configs.py): Kết nối Netmiko SSH thu thập bản sao lưu có dấu thời gian `<hostname>_<timestamp>_backup.cfg` và ghi nhật ký đồng thời vào `automation.log`.
   - [bootstrap_gns3_consoles.py](../../automation/scripts/bootstrap_gns3_consoles.py): Tự động nạp toàn bộ 17 file `startup-config` hợp nhất lên các cổng console GNS3 (`5000–5032`), thay thế biến mật khẩu từ môi trường, sinh khóa RSA-2048 và lưu NVRAM chỉ bằng một câu lệnh.

---

## 11. KIỂM ĐỊNH HỆ THỐNG, KỊCH BẢN FAILOVER & QUY TRÌNH THU THẬP BẰNG CHỨNG GNS3

### 11.1. Kết quả Kiểm Toán Tự Động Toàn Diện (Static Validators & Test Suites)
Toàn bộ mã nguồn và cấu hình đã vượt qua **100% các cổng kiểm định toán học và cú pháp Cisco IOS**:
- **`validate_ip_plan.py`:** Kiểm tra **46 dải IPv4** (19 VLANs, 16 WAN/IXP/DC P2P, 6 Tunnels, 5 khối Loopback) và **6 khối IPv6** $\rightarrow$ **0% chồng lấn**, 100% dung lượng host và địa chỉ HSRP hợp lệ.
- **`validate_phase2_configs.py`:** Kiểm tra 38 file mô-đun $\rightarrow$ **100% PASS** (đủ 10 VLAN, đúng sơ đồ cổng 4x4 của `vIOS-L2`, LACP `Po1`, tách Group HSRPv2 IPv4/IPv6 + Link-Local `FE80::` + `Track 10`, DHCP Relay & DNS Server).
- **`validate_phase3_configs.py`:** **63/63 checks PASS** (OSPFv2/v3 `point-to-point` đối xứng, `ipv6 enable`, `ipv6 unicast-routing` trên Leaf, 6 subnet Tunnel không chồng lấn, `MTU 1400 / MSS 1360 / qos pre-classify`, 0 rò rỉ PSK).
- **`validate_phase4_configs.py`:** **60/60 checks PASS** (17/17 `startup-config` hợp nhất, `ACL-GUEST-IN` & `ACL-IOT-IN` theo từng site trên cả 6 Core Switch, Snooping/DAI/Port-Security, Dual-ISP PAT, quét 55 file `.cfg` đạt **0 hardcoded secrets**).
- **`test_auto_provision.py` & `run_all_lab_tests.py`:** **6/6 unit tests PASS** và **30/30 lab checks PASS** (chế độ `CONFIG_AUDIT` khi GNS3 đóng, tự động chuyển sang chế độ `LIVE` ngay khi GNS3 mở cổng console `5000–5032`).

### 11.2. Kết quả Thực nghiệm Sống trên GNS3, Trích Đoạn CLI Evidence & Quy trình Demo 15 Phút
Toàn bộ 20 node trên `TVI-Lab.gns3` đã được khởi chạy thực tế, nạp 17 cấu hình qua `bootstrap_gns3_consoles.py` và thu thập **8/8 file bằng chứng CLI thật** vào thư mục `evidence/` qua `collect_evidence.py`:
- **Kết quả kiểm chứng đầu-cuối (`HCMC-PC01`):** Xin IP động DHCP thành công từ `HQ-SERVICES-SRV01` (`DORA IP 10.10.0.100/19`, GW `10.10.0.1`, DNS `10.10.32.11`), ping thông `10.10.0.1`, `10.10.32.10`, Internet `8.8.8.8` (qua NAT PAT) và Hà Nội `10.20.0.1` (qua hầm IPsec `Tunnel12`).
- **Kết quả Failover WAN sống (`08_wan_ipsla_eem_failover.txt`):** Khi `shutdown Gi0/1` (ISP-A) trên `HCMC-EDGE-RTR01`, `Track 1` chuyển `Down` và `EEM-ISPA-FAIL` chuyển mạch sang `ISP-B` chỉ sau **~9 giây**; `EEM-ISPA-RESTORE` tự động khôi phục khi bật lại `Gi0/1`.
- **Ba lỗi thực tế phát hiện & vá ngay trong quá trình kiểm định Lab:** (1) Gỡ `spanning-tree portfast default` khỏi Core Switch và tắt `bpduguard` trên cổng trunk `Gi0/1-2` để tránh `err-disabled` khi bó LACP `Po1` khởi tạo; (2) Bật `no ip dhcp snooping information option` trên Access Switch để tránh Core DHCP Relay hủy gói Discover chứa Option 82 với `giaddr = 0.0.0.0`; (3) Bổ sung `permit udp any host 224.0.0.102 eq 1985` và `ff02::66 eq 2029` vào `ACL-IOT-IN` / `TVI-IOT-V6-IN` để ngăn tình trạng HSRP Split-Brain trên `VLAN 70`.

#### Trích đoạn Bằng chứng CLI Thực tế từ GNS3 (`evidence/`)

**1. Dual-ISP eBGP & Overlay MP-BGP (`01_wan_ebgp_summary.txt` — `HCMC-EDGE-RTR01`):**
```text
HCMC-EDGE-RTR01#show ip bgp summary
BGP router identifier 10.254.10.1, local AS number 65010
Neighbor        V           AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
10.253.12.2     4        65020       6       7       22    0    0 00:00:08        2
10.253.13.2     4        65030       6       7       22    0    0 00:00:12        2
10.253.112.2    4        65020      28      31       22    0    0 00:22:12        2
10.255.1.2      4        65101      13       7       22    0    0 00:00:28        3
10.255.1.6      4        65102      36      33       22    0    0 00:23:26        3
```

**2. Hầm GRE/IPsec & Ping Liên Site (`02_ipsec_vti_fullmesh.txt`):**
```text
Interface: Tunnel12  | Profile: TVI-IKEv2-PROF | Session status: UP-ACTIVE
  IKEv2 SA: local 10.255.1.1/500 remote 10.255.2.1/500 Active
  Inbound:  #pkts dec'ed 150 drop 0  | Outbound: #pkts enc'ed 169 drop 0

HCMC-EDGE-RTR01#ping 10.253.12.2
Success rate is 100 percent (5/5), round-trip min/avg/max = 5/8/11 ms
HCMC-EDGE-RTR01#ping 10.253.13.2
Success rate is 100 percent (5/5), round-trip min/avg/max = 8/11/16 ms
```

**3. Chuyển mạch L2 LACP, Rapid-PVST+ & HSRPv2 Dual-Stack (`04_hsrp_loadsharing_status.txt`, `05_layer2_lacp_portchannels.txt`):**
```text
HCMC-CORE-SW01#show etherchannel summary
1      Po1(SU)         LACP      Gi0/1(P)    Gi0/2(P)

HCMC-CORE-SW01#show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.10.48.3      10.10.48.1
Vl40        40   110 P Active  local           10.10.0.3       10.10.0.1
Vl50        50   100 P Standby 10.10.40.3      local           10.10.40.1
Vl60        60   110 P Active  local           10.10.42.3      10.10.42.1
Vl80        80   110 P Active  local           10.10.32.3      10.10.32.1
Vl99        99   100 P Standby 10.10.44.3      local           10.10.44.1
```

**4. DHCP Tập trung, NAT/PAT, ACL Hit Counters & EEM WAN Failover (`06_phase4_nat_pat_statistics.txt`, `08_wan_ipsla_eem_failover.txt`):**
```text
HQ-SERVICES-SRV01#show ip dhcp binding
IP address          Client-ID/Hardware address   Lease expiration        Type
10.10.0.100         0100.5079.6668.00            Dec 03 2026 04:25 AM    Automatic

HCMC-EDGE-RTR01#show ip nat statistics
Peak translations: 5 | Hits: 18  Misses: 0 | CEF Translated packets: 18
Outside interfaces: GigabitEthernet0/1, GigabitEthernet0/2
Inside interfaces:  GigabitEthernet0/0, GigabitEthernet0/3

HCMC-CORE-SW01#show access-lists
Extended IP access list ACL-GUEST-IN -> 80 permit ip any any (636 matches)
Extended IP access list ACL-IOT-IN   -> 80 deny ip any any (582 matches)

HCMC-EDGE-RTR01#show logging | include TVI-WAN-ALERT
*Nov 30 02:49:13.099: %HA_EM-6-LOG: EEM-ISPA-FAIL: %TVI-WAN-ALERT: ISP-A probe FAILED! Dynamic failover to ISP-B in progress.
*Nov 30 02:49:13.596: %HA_EM-6-LOG: EEM-ISPA-FAIL: %TVI-WAN-ALERT: BGP failover to ISP-B completed.
*Nov 30 02:49:46.090: %HA_EM-6-LOG: EEM-ISPA-RESTORE: %TVI-WAN-ALERT: ISP-A probe RECOVERED! Preempting back to ISP-A.
*Nov 30 02:49:46.566: %HA_EM-6-LOG: EEM-ISPA-RESTORE: %TVI-WAN-ALERT: Primary ISP-A restored successfully.
```

Quy trình 4 bước tái hiện Demo 15 phút (hội tụ dưới 3 phút):
1. **Khởi động theo đợt trên GNS3:** Mở `lab/gns3/project-files/TVI-Lab/TVI-Lab.gns3`, bật lần lượt từng nhóm 4–5 thiết bị cách nhau 30 giây (ISP $\rightarrow$ Edge $\rightarrow$ Core $\rightarrow$ Access/DC/SRV01 $\rightarrow$ 3 máy trạm VPCS).
2. **Nạp cấu hình tự động lần đầu (nếu NVRAM trống):** Chạy `python automation/scripts/bootstrap_gns3_consoles.py` để bơm tự động 17 bộ `startup-config`, sinh khóa RSA-2048 và lưu NVRAM.
3. **Cấp IP động & Kiểm chứng Lưu lượng Thật:** Trên console `HCMC-PC01 (:5034)`, `HANOI-PC01 (:5036)`, `DANANG-IOT01 (:5038)` gõ `ip dhcp`, sau đó `ping 8.8.8.8` (kiểm chứng PAT), `ping 10.20.0.100` (kiểm chứng VPN liên site) và `ping 10.30.80.1` (kiểm chứng IoT Đà Nẵng về WMS).
4. **Thu thập Evidence tự động & Biểu diễn Failover:**
   - Chạy `python automation/scripts/collect_evidence.py` và `python testing/run_all_lab_tests.py` (xác nhận toàn bộ 30 bài test chuyển sang cờ `(LIVE)`).
   - **Kịch bản Failover 1 (Đứt đường WAN ISP-A):** Giữ `ping 8.8.8.8` và `ping 10.20.0.1` liên tục, vào `HCMC-EDGE-RTR01` gõ `interface Gi0/1` $\rightarrow$ `shutdown`. Lưu lượng Internet chuyển sang `ISP-B` và lưu lượng liên chi nhánh chuyển sang `Tunnel112` trong **< 12 giây**.
   - **Kịch bản Failover 2 (Đứt Uplink Core Switch):** Vào `HANOI-CORE-SW01` gõ `interface Gi0/0` $\rightarrow$ `shutdown`. `Track 10` hạ độ ưu tiên HSRP từ `110` xuống `90`, `HANOI-CORE-SW02` chiếm quyền Active `.1` trong **< 3 giây** không làm đứt phiên làm việc R&D.

---

## 12. ĐỐI CHIẾU KHOẢNG TRỐNG GIẢ LẬP (GAP ANALYSIS) & LỘ TRÌNH SẢN XUẤT 2030

| Công nghệ Yêu cầu trong Đề bài | Phương án Thực thi trong Lab GNS3 | Nguyên nhân Giới hạn Giả lập | Lộ trình Triển khai Thực tế (2026–2030) |
|---|---|---|---|
| **Data Center EVPN-VXLAN** | L3 Spine–Leaf ECMP chạy OSPFv2/v3 Area 0 | Image `vIOS-L2 15.2` không hỗ trợ NVE VTEP & BGP L2VPN EVPN | Triển khai phần cứng **Cisco Nexus 9300 / Arista 7050X** kích hoạt MP-BGP EVPN VXLAN trên nền Underlay sẵn có |
| **SD-WAN & MPLS Underlay** | Dual-ISP eBGP + Dual-Cloud GRE/IPsec + IP SLA/EEM | Tái hiện trọn vẹn nguyên lý tách Underlay/Overlay và SLA steering trên IOS | Nâng cấp lên **Cisco Catalyst SD-WAN (vManage / vSmart / Edge)** với Application-Aware Routing theo thời gian thực |
| **ZTNA / SASE cho Remote Work** | Phân vùng Zero-Trust nội khu bằng ACL & DAI | Môi trường GNS3 offline không có Cloud IdP / SASE PoP | Tích hợp **Cisco Secure Access / Cloudflare One** xác thực liên tục theo danh tính (OIDC/SAML + Device Posture) |
| **NGFW / Zone-Based FW & 802.1X**| Extended IPv4/IPv6 ACLs, Port-Security, Snooping | Giới hạn tính năng DPI L7 và RADIUS trên lab 16GB RAM | Đặt cặp **NGFW (Firepower / Palo Alto HA)** tại biên và **Cisco ISE** cấp phát Dynamic VLAN qua 802.1X |
| **WLC / CAPWAP & Wi-Fi 6/7** | Mô phỏng cổng AP chuyên dụng trên `VLAN 60` & `70` | GNS3 không mô phỏng tầng vật lý sóng vô tuyến RF | Triển khai cặp **Catalyst 9800 WLC HA + AP Wi-Fi 7** sử dụng đường hầm CAPWAP cho kho AGV Đà Nẵng |
| **Backbone 10/40 Gbps tại HQ** | Giao diện ảo `GigabitEthernet` gộp kênh LACP | Giới hạn thông lượng NIC ảo hóa QEMU e1000 | Nâng cấp đường trục quang **QSFP28 40/100G** tại DC và **SFP28 25G** từ Access lên Core |

---

## 13. THÁCH THỨC KỸ THUẬT THỰC TẾ & GIẢI PHÁP XỬ LÝ TRIỆT ĐỂ (CHALLENGES & SOLUTIONS)

1. **Bẫy đảo ngược Slot/Port của `vIOS-L2` trong GNS3 (`{0}/{1}` vs `{1}/{0}`) & Giới hạn cổng 4x4:**  
   *Thách thức:* Trong GNS3 với `port_segment_size = 4`, biến `{0}` là chỉ số port và `{1}` là chỉ số slot. Khai báo nhầm `GigabitEthernet{0}/{1}` khiến giao diện GNS3 hiển thị `Gi0/1` nhưng máy ảo IOS thật lại nhận là `Gi1/0` (`adapter 4`), đồng thời các lệnh `Gi0/4..24` bị IOS báo lỗi cú pháp vì mỗi slot chỉ có 4 cổng (`0..3`).  
   *Giải pháp:* Chuẩn hóa toàn bộ 11 switch trong `TVI-Lab.gns3` sang `GigabitEthernet{1}/{0}`, ánh xạ lại chính xác 32 liên kết (`0` lỗi lệch cổng) và quy hoạch lại cổng Access theo đúng ma trận `Gi0/0..3`, `Gi1/0..3`.
2. **Xung đột Group ID trong HSRPv2 Dual-Stack & Lỗi rỗng bảng định tuyến OSPF do lệch Network-Type:**  
   *Thách thức:* Gán chung một số Group HSRP cho cả IPv4 và IPv6 bị Cisco IOS từ chối; đồng thời đặt `point-to-point` một chiều trên Core nhưng để mặc định `broadcast` trên Edge khiến OSPF vẫn báo `FULL` nhưng thuật toán Dijkstra SPF bỏ qua toàn bộ tuyến học được.  
   *Giải pháp:* Tách bạch hoàn toàn Group `V` (IPv4) và Group `100+V` (IPv6 kèm Link-Local `FE80::V:1`), đồng thời ép kiểu `point-to-point` + `ipv6 enable` đối xứng trên cả hai đầu mọi liên kết L3.
3. **Nguy cơ Mất kết nối Liên Chi Nhánh khi Đứt ISP-A & Blackhole tại Core Chi Nhánh:**  
   *Thách thức:* Nếu chỉ gắn GRE/IPsec vào cổng ISP-A, khi ISP-A sập thì toàn bộ VPN nội bộ và DHCP Relay về HQ cũng sập theo; tương tự, nếu đứt cổng `Gi0/0` trên `HANOI-CORE-SW01` mà thiếu HSRP Track thì lưu lượng R&D bị hút vào ngõ cụt.  
   *Giải pháp:* Thiết kế cặp hầm dự phòng `Tunnel112/113/123` qua ISP-B kết hợp liên kết IXP giữa hai ISP, đồng thời bổ sung `track 10` hạ độ ưu tiên HSRP kèm phiên OSPF dự phòng ngang qua `Vlan99`.
4. **Phân loại QoS cho Gói tin VoIP đi trong Đường hầm Mã hóa IPsec & Phân mảnh MTU:**  
   *Thách thức:* Sau khi đóng gói IPsec ESP, cổng vật lý `Gi0/1` không còn đọc được cổng UDP RTP bên trong gói mã hóa và kích thước gói vượt 1500 byte gây phân mảnh.  
   *Giải pháp:* Kích hoạt **`qos pre-classify`** trên cả giao diện Tunnel lẫn IPsec Profile để giữ thông tin phân loại cho hàng đợi LLQ `priority percent 20`, kết hợp kẹp `ip mtu 1400` và `ip tcp adjust-mss 1360`.
5. **Đảm bảo Tính Bất Biến (Idempotency) & Bảo vệ Console khi Tự động hóa AAA:**  
   *Thách thức:* Đẩy danh sách AAA `default` lên thiết bị làm khóa luôn cổng `Console 0` trong GNS3, và việc đẩy lặp lại toàn bộ cấu hình ở mỗi lần chạy vi phạm nguyên tắc IaC.  
   *Giải pháp:* Sử dụng danh sách xác thực đặt tên riêng `TVI-VTY-AUTH` chỉ gắn trên `line vty`, kết hợp bộ lọc `filter_missing_commands()` đối chiếu `running-config` trước khi đẩy lệnh và che giấu toàn bộ mật khẩu trong file sao lưu.
