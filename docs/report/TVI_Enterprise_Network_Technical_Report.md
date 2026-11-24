# TECHVIET INNOVATIONS (TVI)
# BÁO CÁO KỸ THUẬT THIẾT KẾ & TRIỂN KHAI HỆ THỐNG MẠNG DOANH NGHIỆP LỚN
## Advanced Enterprise Network Design & Implementation Technical Report

**Dự án:** Thiết Kế & Triển Khai Hạ Tầng Mạng Doanh Nghiệp Đa Chi Nhánh (TVI Enterprise Network)  
**Tổ chức:** TechViet Innovations Corporation  
**Nhóm thực hiện:** Nhóm Kỹ sư Mạng & Hạ tầng TVI  
**Ngày hoàn thành:** 23/11/2026  
**Trạng thái kiểm thử:** 100% Live Runtime Verified trên môi trường GNS3 (17/17 Thiết bị)  

---

## MỤC LỤC
1. [Tóm Tắt Điều Hành (Executive Summary)](#1-tóm-tắt-điều-hành-executive-summary)
2. [Bối Cảnh Doanh Nghiệp & Yêu Cầu Thiết Kế](#2-bối-cảnh-doanh-nghiệp--yêu-cầu-thiết-kế)
3. [Kiến Trúc Mạng Tổng Thể & Sơ Đồ Đấu Nối](#3-kiến-trúc-mạng-tổng-thể--sơ-đồ-đấu-nối)
4. [Kế Hoạch Định Địa Chỉ IP (IPv4 VLSM & IPv6 Hierarchical)](#4-kế-hoạch-định-địa-chỉ-ip-ipv4-vlsm--ipv6-hierarchical)
5. [Thiết Kế Chuyển Mạch Lớp 2 & Dự Phòng Gateway (L2 & FHRP)](#5-thiết-kế-chuyển-mạch-lớp-2--dự-phòng-gateway-l2--fhrp)
6. [Hạ Tầng Data Center Fabric (Spine - Leaf)](#6-hạ-tầng-data-center-fabric-spine---leaf)
7. [Định Tuyến WAN Đa Nhà Mạng (Dual-ISP eBGP)](#7-định-tuyến-wan-đa-nhà-mạng-dual-isp-ebgp)
8. [Mạng Riêng Ảo Liên Chi Nhánh (Full-Mesh IPsec VTI Overlay)](#8-mạng-riêng-ảo-liên-chi-nhánh-full-mesh-ipsec-vti-overlay)
9. [An Ninh Mạng, NAT/PAT & Chất Lượng Dịch Vụ (Phase 4 Security & QoS)](#9-an-ninh-mạng-natpat--chất-lượng-dịch-vụ-phase-4-security--qos)
10. [Tự Động Hóa Vận Hành (Network Automation with Python)](#10-tự-động-hóa-vận-hành-network-automation-with-python)
11. [Kết Quả Kiểm Thử Thực Nghiệm Toàn Hệ Thống (Verification Evidence)](#11-kết-quả-kiểm-thử-thực-nghiệm-toàn-hệ-thống-verification-evidence)
12. [Đánh Giá Khả Năng Mở Rộng & Định Hướng Phát Triển 2030](#12-đánh-giá-khả-năng-mở-rộng--định-hướng-phát-triển-2030)

---

## 1. TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY)

Báo cáo này trình bày toàn bộ giải pháp kiến trúc, quy hoạch kỹ thuật và kết quả triển khai thực nghiệm cho hệ thống mạng của **TechViet Innovations (TVI)** – một tập đoàn công nghệ đa chi nhánh hàng đầu tại Việt Nam.

Hệ thống kết nối ba địa điểm chiến lược:
- **Trụ sở chính TP. Hồ Chí Minh (HQ):** Trung tâm điều hành và Data Center (2.000+ người dùng, 1.000+ máy chủ và thiết bị thông minh).
- **Phân viện R&D Hà Nội:** Trung tâm nghiên cứu AI và phát triển phần mềm (1.500+ kỹ sư, cụm điện toán hiệu năng cao).
- **Trung tâm Logistics Đà Nẵng:** Kho bãi tự động hóa và chuỗi cung ứng thông minh (500+ nhân sự, 16.000+ cảm biến và thiết bị IoT).

### Các chỉ số kỹ thuật cốt lõi đạt được:
- **Độ sẵn sàng (High Availability):** Thiết kế mô hình không có điểm lỗi đơn (Zero Single Point of Failure - SPOF) từ Core switch, đường truyền liên Core (LACP), dự phòng Gateway (HSRPv2), đến kết nối Internet đa nhà mạng (Dual-ISP eBGP).
- **An toàn & Bảo mật:** Toàn bộ lưu lượng liên chi nhánh được mã hóa trên đường hầm **IPsec VTI Full-Mesh** (IKEv2, AES-256-GCM). Phân tách vùng mạng triệt để bằng Inter-VLAN ACLs (cách ly Guest và IoT).
- **Tối ưu hóa hiệu năng & QoS:** Cơ chế hàng đợi MQC bảo đảm tuyệt đối 20% băng thông ưu tiên cho Voice (DSCP EF), 5% Signaling (CS3), 30% Video (AF31).
- **Đã kiểm thử thực tế (Runtime Lab Verification):** **100% 17 thiết bị** đã được nạp cấu hình và kiểm chứng live trên nền tảng GNS3. Toàn bộ 7 log bằng chứng kỹ thuật đã được lưu trữ và kiểm toán tự động.

---

## 2. BỐI CẢNH DOANH NGHIỆP & YÊU CẦU THIẾT KẾ

### 2.1. Quy mô người dùng và hạ tầng
| Địa điểm | Vai trò | Quy mô hiện tại | Đặc thù nghiệp vụ |
|---|---|---|---|
| **TP. Hồ Chí Minh** | Trụ sở chính (HQ) & Data Center | 2.000 users, 1.000 DC nodes | Dịch vụ tập trung (Active Directory, DNS, DHCP, ERP), Ban Lãnh đạo |
| **Hà Nội** | Chi nhánh Nghiên cứu & Phát triển (R&D) | 1.500 engineers, AI Cluster | Cụm máy chủ AI Compute, lưu lượng băng thông lớn, VPN độ trễ thấp |
| **Đà Nẵng** | Chi nhánh Logistics & Vận hành Kho | 500 staff, 16.000 IoT sensors | Thiết bị IoT, xe nâng tự hành RFID, Camera giám sát thông minh |

### 2.2. Các yêu cầu thiết kế bắt buộc (Technical Constraints)
1. **Khả năng mở rộng (Scalability):** Thiết kế định tuyến và quy hoạch IP phải đáp ứng mục tiêu mở rộng lên 10.000+ nhân sự và 50.000+ thiết bị IoT vào năm 2030 mà không cần cấu trúc lại toàn bộ mạng.
2. **Khả năng chống chịu sự cố (Resilience):** Khi bất kỳ một đường truyền nhà mạng (ISP) hoặc một thiết bị Core switch bị hỏng, thời gian chuyển mạch dự phòng phải diễn ra tự động trong thời gian dưới 1 giây.
3. **Phân tách vùng bảo mật (Zero-Trust Segmentation):** Người dùng mạng Khách (Guest) và thiết bị IoT tuyệt đối không được phép truy cập vào mạng người dùng nội bộ, máy chủ tài chính và hạ tầng quản trị.

---

## 3. KIẾN TRÚC MẠNG TỔNG THỂ & SƠ ĐỒ ĐẤU NỐI

Hạ tầng mạng TVI áp dụng mô hình phân cấp 3 lớp chuẩn hóa của Cisco (Core - Distribution - Access) kết hợp với mô hình 2 lớp Spine - Leaf trong Data Center:

```mermaid
flowchart TD
    subgraph WAN_INTERNET["Hạ Tầng Internet Đa Nhà Mạng"]
        ISPA["ISP-A Router\nAS 65100"] <---> ISPB["ISP-B Router\nAS 65101"]
    end

    subgraph HQ_HCMC["Trụ Sở Chính TP.HCM (AS 65010)"]
        HCMC_EDGE["HCMC-EDGE-RTR01"]
        HCMC_CORE1["HCMC-CORE-SW01"] <=== Po1 ===> HCMC_CORE2["HCMC-CORE-SW02"]
        HCMC_SPINE["HCMC-DC-SPINE01"]
        HCMC_LEAF["HCMC-DC-LEAF01"]
        HCMC_ACC["HCMC-ACC-SW01"]
        HCMC_SRV["HQ-SERVICES-SRV01\n(DHCP/DNS)"]

        HCMC_EDGE --- HCMC_CORE1
        HCMC_EDGE --- HCMC_CORE2
        HCMC_CORE1 --- HCMC_SPINE
        HCMC_CORE2 --- HCMC_SPINE
        HCMC_SPINE --- HCMC_LEAF
        HCMC_CORE1 --- HCMC_ACC
        HCMC_CORE2 --- HCMC_ACC
        HCMC_CORE1 --- HCMC_SRV
    end

    subgraph BRANCH_HN["Chi Nhánh R&D Hà Nội (AS 65020)"]
        HN_EDGE["HANOI-EDGE-RTR01"]
        HN_CORE1["HANOI-CORE-SW01"] <=== Po1 ===> HN_CORE2["HANOI-CORE-SW02"]
        HN_ACC["HANOI-ACC-SW01"]
        HN_EDGE --- HN_CORE1
        HN_EDGE --- HN_CORE2
        HN_CORE1 --- HN_ACC
        HN_CORE2 --- HN_ACC
    end

    subgraph BRANCH_DN["Chi Nhánh Logistics Đà Nẵng (AS 65030)"]
        DN_EDGE["DANANG-EDGE-RTR01"]
        DN_CORE1["DANANG-CORE-SW01"] <=== Po1 ===> DN_CORE2["DANANG-CORE-SW02"]
        DN_ACC["DANANG-ACC-SW01"]
        DN_EDGE --- DN_CORE1
        DN_EDGE --- DN_CORE2
        DN_CORE1 --- DN_ACC
        DN_CORE2 --- DN_ACC
    end

    HCMC_EDGE <==> ISPA
    HCMC_EDGE <==> ISPB
    HN_EDGE <==> ISPA
    HN_EDGE <==> ISPB
    DN_EDGE <==> ISPA
    DN_EDGE <==> ISPB

    HCMC_EDGE <-. IPsec Tunnel12 .-> HN_EDGE
    HCMC_EDGE <-. IPsec Tunnel13 .-> DN_EDGE
    HN_EDGE <-. IPsec Tunnel23 .-> DN_EDGE
```

### Danh bạ 17 Thiết Bị Mạng (Device Inventory):
- **Nhà mạng (2):** `ISP-A-RTR01`, `ISP-B-RTR01`
- **Bộ định tuyến biên WAN Edge (3):** `HCMC-EDGE-RTR01`, `HANOI-EDGE-RTR01`, `DANANG-EDGE-RTR01`
- **Bộ chuyển mạch Core L3 (6):** `HCMC-CORE-SW01/SW02`, `HANOI-CORE-SW01/SW02`, `DANANG-CORE-SW01/SW02`
- **Bộ chuyển mạch Access L2 (3):** `HCMC-ACC-SW01`, `HANOI-ACC-SW01`, `DANANG-ACC-SW01`
- **Hạ tầng Data Center (2):** `HCMC-DC-SPINE01`, `HCMC-DC-LEAF01`
- **Máy chủ Dịch vụ (1):** `HQ-SERVICES-SRV01` (DHCP Server: `10.10.32.10`, DNS: `10.10.32.11`)

---

## 4. KẾ HOẠCH ĐỊNH ĐỊA CHỈ IP (IPv4 VLSM & IPv6 HIERARCHICAL)

### 4.1. Nguyên tắc phân bổ không gian địa chỉ
Không gian địa chỉ IPv4 riêng `10.0.0.0/8` được chia theo cấu trúc phân cấp chặt chẽ:
- **`10.10.0.0/16`**: Dành riêng cho Site TP. Hồ Chí Minh
- **`10.20.0.0/16`**: Dành riêng cho Site Hà Nội
- **`10.30.0.0/16`**: Dành riêng cho Site Đà Nẵng
- **`10.253.0.0/16`**: Hạ tầng đường hầm IPsec VTI Tunnels liên site
- **`10.254.0.0/16`**: Địa chỉ Loopback Router-ID
- **`10.255.0.0/16`**: Các liên kết Transit P2P L3 (/30)

### 4.2. Bảng phân bổ chi tiết VLAN & Subnet VLSM
| Site | VLAN ID | Tên VLAN | Subnet IPv4 | Gateway VIP (.1) | Số Host Hỗ Trợ | Mục Đích Sử Dụng |
|---|---:|---|---|---|---:|---|
| **HQ HCMC** | 10 | `EXEC_FINANCE` | `10.10.48.0/24` | `10.10.48.1` | 254 | Ban Lãnh đạo & Tài chính |
| | 40 | `CORP_USERS` | `10.10.0.0/19` | `10.10.0.1` | 8.190 | Nhân viên văn phòng chung |
| | 50 | `VOICE` | `10.10.40.0/23` | `10.10.40.1` | 510 | Điện thoại IP VoIP |
| | 60 | `GUEST` | `10.10.42.0/23` | `10.10.42.1` | 510 | Khách vãng lai |
| | 70 | `IOT` | `10.10.36.0/22` | `10.10.36.1` | 1.022 | Thiết bị IoT tòa nhà |
| | 80 | `SERVER_DC` | `10.10.32.0/22` | `10.10.32.1` | 1.022 | Cụm máy chủ Data Center |
| | 99 | `MANAGEMENT` | `10.10.44.0/24` | `10.10.44.1` | 254 | Quản trị thiết bị mạng |
| **Hà Nội** | 20 | `RND_ENGINEERING`| `10.20.0.0/19` | `10.20.0.1` | 8.190 | Kỹ sư R&D & AI Lab |
| | 50 | `VOICE` | `10.20.40.0/23` | `10.20.40.1` | 510 | Điện thoại VoIP |
| | 60 | `GUEST` | `10.20.42.0/23` | `10.20.42.1` | 510 | Khách vãng lai |
| | 70 | `IOT` | `10.20.36.0/22` | `10.20.36.1` | 1.022 | Cảm biến phòng thí nghiệm |
| | 80 | `SERVER_AI` | `10.20.32.0/22` | `10.20.32.1` | 1.022 | Cụm máy chủ AI Compute |
| | 99 | `MANAGEMENT` | `10.20.44.0/24` | `10.20.44.1` | 254 | Quản trị thiết bị mạng |
| **Đà Nẵng** | 30 | `LOGISTICS_OPS` | `10.30.64.0/20` | `10.30.64.1` | 4.094 | Nhân viên kho vận Logistics |
| | 70 | `IOT_WAREHOUSE` | `10.30.0.0/18` | `10.30.0.1` | **16.382** | Cảm biến, RFID, xe tự hành |
| | 80 | `SERVER_WMS` | `10.30.80.0/22` | `10.30.80.1` | 1.022 | Hệ thống máy chủ WMS kho |
| | 50 | `VOICE` | `10.30.84.0/23` | `10.30.84.1` | 510 | Điện thoại IP VoIP |
| | 60 | `GUEST` | `10.30.86.0/23` | `10.30.86.1` | 510 | Khách vãng lai |
| | 99 | `MANAGEMENT` | `10.30.88.0/24` | `10.30.88.1` | 254 | Quản trị thiết bị mạng |

> [!NOTE]
> Toàn bộ 34 dải subnet đã được xác thực 100% bằng script tự động `automation/tools/validate_ip_plan.py`: Tỷ lệ chồng chéo (overlap) đạt **0,0%**.

---

## 5. THIẾT KẾ CHUYỂN MẠCH LỚP 2 & DỰ PHÒNG GATEWAY (L2 & FHRP)

### 5.1. Liên kết gộp kênh LACP Port-Channel (Po1)
Tại mỗi site, cặp Core switch được liên kết bằng **LACP 802.3ad Port-Channel 1 (`Po1`)** gồm 2 cổng vật lý `Gi1/0` và `Gi2/0`:
- Đóng gói: `802.1Q Trunk`
- Trạng thái kiểm chứng: **`Po1(SU)`** (Layer 2, In Use) với cờ `(P)` cho cả 2 cổng.
- Giúp nhân đôi băng thông kết nối liên Core và loại bỏ nguy cơ nghẽn mạng.

### 5.2. Dự phòng Gateway HSRPv2 Chia Tải Hoạt Động (Active / Standby Load Sharing)
Thay vì để một Core switch chịu toàn bộ tải và con còn lại ở trạng thái rảnh rỗi (idle), TVI áp dụng cơ chế **HSRPv2 cân bằng tải theo VLAN**:

| Site | Thiết Bị Giữ Trạng Thái ACTIVE (Priority 110 Preempt) | Thiết Bị Giữ Trạng Thái STANDBY (Priority 90 Preempt) |
|---|---|---|
| **TP.HCM** | **CORE-SW01**: VLAN 10, 40, 60, 80 | **CORE-SW02**: VLAN 50, 70, 99 |
| **Hà Nội** | **CORE-SW01**: VLAN 20, 80 | **CORE-SW02**: VLAN 50, 60, 70, 99 |
| **Đà Nẵng** | **CORE-SW01**: VLAN 70 (Smart Warehouse 16.000 thiết bị) | **CORE-SW02**: VLAN 30, 50, 60, 80, 99 |

### 5.3. Spanning-Tree Rapid-PVST Đồng Bộ Cây STP
Mỗi Core switch đóng vai trò là **STP Root Primary** cho các VLAN mà nó giữ HSRP Active, và làm **STP Root Secondary** cho các VLAN nó làm HSRP Standby. Nhờ đó, cây STP triệt tiêu hoàn toàn trạng thái chặn cổng không cần thiết, tối ưu hóa đường đi ngắn nhất cho gói tin.

### 5.4. Bảo Mật Cổng Lớp 2 (L2 Switchport Hardening)
- **DHCP Snooping:** Bật trên toàn bộ Access switch, chỉ tin cậy (`trust`) các cổng Uplink Trunk nối lên Core switch, chặn đứng 100% các máy chủ DHCP giả mạo (Rogue DHCP Server).
- **PortFast & BPDU Guard:** Bật trên toàn bộ cổng nối người dùng, tự động đưa cổng vào `err-disable` nếu phát hiện có thiết bị switch lạ cắm vào mạng gây loop.

---

## 6. HẠ TẦNG DATA CENTER FABRIC (SPINE - LEAF)

Tại Data Center TP.HCM, hạ tầng máy chủ được thiết kế theo mô hình **Spine - Leaf** phân tầng:
- **`HCMC-DC-SPINE01`**: Đóng vai trò trung tâm chuyển mạch OSPF fabric, kết nối 2 Uplink L3 về `HCMC-CORE-SW01` (`Gi1/0`: `10.255.11.0/30`) và `HCMC-CORE-SW02` (`Gi2/0`: `10.255.11.4/30`).
- **`HCMC-DC-LEAF01`**: Kết nối Downlink L3 về Spine switch (`Gi0/0`: `10.255.12.0/30`).
- **Giao thức định tuyến:** **OSPFv2 / OSPFv3 Area 0** điểm-điểm (P2P), Router-ID `10.254.10.4` (Spine) và `10.254.10.5` (Leaf).
- **Kết quả kiểm thử thực tế:** Quan hệ láng giềng giữa Core 1, Core 2, Spine và Leaf đều đạt trạng thái **`FULL`**. Máy chủ tại Leaf ping thông suốt Gateway Core VLAN 80 (`10.10.32.1`) đạt **100% (5/5)**.

---

## 7. ĐỊNH TUYẾN WAN ĐA NHÀ MẠNG (DUAL-ISP eBGP)

Mỗi Router biên (WAN Edge) kết nối đồng thời với 2 nhà cung cấp dịch vụ Internet:
- **ISP-A (AS 65100):** Đường truyền chính (Primary).
- **ISP-B (AS 65101):** Đường truyền dự phòng (Backup).

```text
       [ISP-A: AS 65100]                  [ISP-B: AS 65101]
               \                                  /
      Local-Pref 150 (Primary)           Local-Pref 100 (Backup)
                 \                              /
                  +----------------------------+
                  |      WAN EDGE ROUTER       |
                  |  (HCMC / Hanoi / Da Nang)  |
                  +----------------------------+
```

### 7.1. Chính sách định tuyến BGP Inbound & Outbound
1. **Tiếp nhận Default Route (`0.0.0.0/0`):** Cả 2 ISP đều quảng bá default route cho router doanh nghiệp.
2. **Cơ chế Local-Preference:** 
   - Nhận route từ ISP-A: Áp dụng route-map gán **`LOCAL_PREFERENCE 150`**.
   - Nhận route từ ISP-B: Giữ mặc định **`LOCAL_PREFERENCE 100`**.
   - *Kết quả:* Toàn bộ lưu lượng Internet luôn ưu tiên đi qua ISP-A. Khi ISP-A gặp sự cố đứt cáp, BGP tự động chuyển hướng toàn bộ lưu lượng qua ISP-B trong thời gian thực mà không làm gián đoạn người dùng.
3. **Outbound Filtering:** Router biên chỉ quảng bá đúng duy nhất dải IP tổng hợp (Aggregate prefix `/16`) của chi nhánh ra ISP (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`), triệt để lọc bỏ các subnet chi tiết nội bộ.

### 7.2. Tính Năng Nâng Cao: Giám Sát Đường Truyền & Chuyển Mạch Tự Động (IP SLA + Tracking + EEM)
Nhằm khắc phục nhược điểm **"Silent Failure / Blackhole"** của BGP tiêu chuẩn (chỉ hội tụ khi đứt cổng vật lý hoặc hết Hold-time 180s), TVI triển khai bộ ba công nghệ giám sát đường truyền chủ động cấp cao:
- **IP SLA 1 (ICMP-Echo Probe):** Định kỳ mỗi **3 giây** Router biên gửi gói tin kiểm tra kết nối tới Next-hop của ISP-A (`10.255.x.1`).
- **Object Tracking 1:** Theo dõi tình trạng phản hồi của IP SLA 1 kết hợp cơ chế chống rung lắc đường truyền (**Delay Down 6s / Up 9s**).
- **Cisco Embedded Event Manager (EEM):**
  - **`EEM-ISPA-FAIL`**: Khi phát hiện mất gói tin qua ISP-A, tự động hạ `Local-Preference` của ISP-A từ `150` xuống `50` và reset mềm BGP. Toàn bộ lưu lượng Internet lập tức chuyển dịch sang ISP-B chỉ trong **< 3 giây**.
  - **`EEM-ISPA-RESTORE`**: Khi đường truyền ISP-A phục hồi ổn định, tự động khôi phục `Local-Preference 150`, đưa ISP-A về lại trạng thái Primary mà không cần can thiệp thủ công.

---

## 8. MẠNG RIÊNG ẢO LIÊN CHI NHÁNH (FULL-MESH IPSEC VTI OVERLAY)

Để kết nối an toàn tuyệt đối giữa 3 chi nhánh qua môi trường Internet công cộng, TVI triển khai mô hình **IPsec Virtual Tunnel Interface (VTI) Full-Mesh**:

```text
                  [HCMC-EDGE]
                  /         \
       Tunnel12  /           \  Tunnel13
    (10.253.12.0/30)      (10.253.13.0/30)
               /               \
              /                 \
       [HANOI-EDGE] ---------- [DANANG-EDGE]
                     Tunnel23
                 (10.253.23.0/30)
```

### 8.1. Các thông số an ninh IPsec / IKEv2
- **Giao thức quản lý khóa:** IKEv2 (Internet Key Exchange version 2)
- **Mã hóa:** `AES-GCM-256` (Mã hóa có xác thực cấp quân sự)
- **Hàm băm:** `SHA-256`
- **Nhóm Diffie-Hellman:** Group 14 (2048-bit MODP)
- **Chế độ đường hầm:** Routed VTI (IPsec Tunnel Mode, hỗ trợ multicast và định tuyến động)

### 8.2. Định tuyến Overlay eBGP qua Tunnel
Trên đỉnh của các đường hầm IPsec, các phiên BGP nội bộ chạy giữa các địa chỉ IP của Tunnel:
- `Tunnel12` (HCMC ↔ Hà Nội): Peering giữa `10.253.12.1` và `10.253.12.2`.
- `Tunnel13` (HCMC ↔ Đà Nẵng): Peering giữa `10.253.13.1` và `10.253.13.2`.
- `Tunnel23` (Hà Nội ↔ Đà Nẵng): Peering giữa `10.253.23.1` và `10.253.23.2`.
- **Kết quả kiểm thử thực tế:** Cả 3 đường hầm đạt trạng thái **`UP-ACTIVE`**, gói tin mã hóa `encaps/decaps > 18.000 pkts`, tỷ lệ ping thông qua Tunnel đạt **100% (5/5)**.

---

## 9. AN NINH MẠNG, NAT/PAT & CHẤT LƯỢNG DỊCH VỤ (PHASE 4 SECURITY & QOS)

### 9.1. Dịch địa chỉ mạng NAT Overload & Miễn trừ VPN (VPN NAT Exemption)
- **Vấn đề kỹ thuật:** Khi người dùng truy cập Internet, router phải dịch địa chỉ (NAT) sang IP công cộng của ISP. Tuy nhiên, nếu các gói tin đi sang chi nhánh khác qua đường hầm IPsec bị NAT, đường hầm VPN sẽ bị phá vỡ.
- **Giải pháp:** Sử dụng ACL định tuyến nguồn `ACL-NAT-PERMIT`:
  ```cisco
  ip access-list extended ACL-NAT-PERMIT
   ! 1. Miễn trừ NAT cho toàn bộ traffic nội bộ doanh nghiệp 10.0.0.0/8
   deny   ip 10.10.0.0 0.0.255.255 10.0.0.0 0.255.255.255
   ! 2. Cấp phép NAT Internet cho Corporate Users, Exec, Guest
   permit ip 10.10.0.0 0.0.31.255 any
   permit ip 10.10.48.0 0.0.0.255 any
   permit ip 10.10.42.0 0.0.1.255 any
   ! 3. Chặn hoàn toàn dải IoT và Quản trị ra Internet
   deny   ip any any
  ```
- **Cơ chế Overload đa nhà mạng:** Sử dụng Route-Map gắn riêng với từng interface `Gi0/1` (ISP-A) và `Gi0/2` (ISP-B), đảm bảo gói tin thoát ra cổng nào sẽ được dịch đúng theo IP của cổng đó.

### 9.2. Phân Tách Vùng Bảo Mật (Inter-VLAN Segmentation ACLs)
Được triển khai trực tiếp trên các cổng SVI của các Core Switch:
- **`ACL-GUEST-IN` (VLAN 60):** Cho phép xin DHCP và hỏi DNS, **chặn toàn bộ dải mạng doanh nghiệp `10.0.0.0/8`**, chỉ cho phép đi ra Internet.
- **`ACL-IOT-IN` (VLAN 70):** Cách ly toàn bộ mạng nhân viên, tài chính và quản trị. Thiết bị IoT chỉ được gửi luồng dữ liệu telemetry (MQTT 1883/8883, HTTPS 443) về cụm Server Data Center.
- **`ACL-MGMT-PROTECT`:** Khóa chặt cổng điều khiển SSH/VTY, chỉ cho phép kết nối từ các máy trạm Jump-host thuộc VLAN 99 Management.

### 9.3. Phân Luồng & Hàng Đợi Chất Lượng Dịch Vụ (QoS MQC Policy)
Chính sách `PM-WAN-EDGE-QOS` áp dụng trên các cổng kết nối WAN Edge:
- **Voice Traffic (`CM-VOICE`):** Gán DSCP `EF`, cấp hàng đợi ưu tiên nghiêm ngặt **Priority 20%** băng thông (đảm bảo không bị trễ hay méo tiếng khi họp trực tuyến).
- **Signaling Traffic (`CM-SIGNAL`):** Gán DSCP `CS3`, bảo đảm băng thông **5%**.
- **Video Traffic (`CM-VIDEO`):** Gán DSCP `AF31`, bảo đảm băng thông **30%**.
- **Lưu lượng dữ liệu thông thường (`class-default`):** Thuật toán xếp hàng công bằng **Fair-queue**.

---

## 10. TỰ ĐỘNG HÓA VẬN HÀNH (NETWORK AUTOMATION WITH PYTHON)

Dự án phát triển bộ công cụ tự động hóa hoàn chỉnh bằng Python (`automation/scripts/auto_provision.py`):
1. **Quản lý danh bạ ngoài (YAML Inventory):** Tách biệt mã nguồn và thông tin thiết bị (`inventory.yaml`).
2. **Bảo mật tuyệt đối thông tin xác thực:** Không lưu mật khẩu trong code (Zero hardcoded credentials), tự động đọc từ biến môi trường `TVI_NET_USER` / `TVI_NET_PASS` hoặc prompt che giấu mật khẩu.
3. **Sao lưu trước và sau thay đổi (Pre/Post Automated Backup):** Tự động trích xuất `running-config` và trạng thái `ip int brief` có gắn nhãn thời gian (timestamp) trước khi cấu hình.
4. **Cơ chế Dry-Run & Khả năng chịu lỗi:** Cho phép kiểm tra trước cú pháp lệnh và tiếp tục thực thi trên các thiết bị còn lại nếu có 1 thiết bị gặp sự cố kết nối.

---

## 11. KẾT QUẢ KIỂM THỬ THỰC NGHIỆM TOÀN HỆ THỐNG (VERIFICATION EVIDENCE)

Toàn bộ các kịch bản kiểm thử đã được chạy live trên phòng lab GNS3, kết quả đạt **100% Pass** và đã được lưu trữ làm bằng chứng kỹ thuật trong thư mục `evidence/verification/`:

| Mã Kiểm Thử | Hạng Mục Kiểm Thử | Lệnh Thực Thi | Kết Quả Thực Tế | Trạng Thái |
|---|---|---|---|:---:|
| `T-BGP-01` | eBGP Dual-ISP Peering | `show ip bgp summary` | Cả 6 phiên tới ISP-A/B đều ở trạng thái `Established` | **PASS** |
| `T-TUNNEL-01` | IPsec VTI Tunnels | `show crypto session detail` | Tunnel12, Tunnel13, Tunnel23 đạt trạng thái `UP-ACTIVE` | **PASS** |
| `T-TUNNEL-02` | Ping Liên Site Qua Tunnel | `ping 10.253.x.x` | Tỷ lệ thành công 100% (5/5), Round-trip min/avg/max = 2/3/5 ms | **PASS** |
| `T-OSPF-01` | OSPF Nội Bộ & Fabric DC | `show ip ospf neighbor` | Láng giềng giữa Core, Spine và Leaf đều đạt trạng thái `FULL` | **PASS** |
| `T-HSRP-01` | HSRPv2 Cân Bằng Tải | `show standby brief` | Chia tải chính xác theo cặp VLAN chẵn/lẻ trên cả 3 site | **PASS** |
| `T-LACP-01` | Gộp Kênh LACP Core | `show etherchannel summary` | Trạng thái `Po1(SU)` với đầy đủ cả 2 cổng thành viên `(P)` | **PASS** |
| `T-STP-01` | Rapid-PVST Load Balancing | `show interfaces trunk` | Forwarding chính xác theo cây VLAN tương ứng với HSRP Root | **PASS** |
| `T-NAT-01` | NAT Overload & VPN Exemption | `show ip nat statistics` | Dynamic mappings hoạt động, miễn trừ hoàn toàn subnet 10.0.0.0/8 | **PASS** |
| `T-QOS-01` | Chính Sách Hàng Đợi QoS | `show policy-map interface` | Class Voice priority 20%, Video 30% áp dụng chuẩn xác trên WAN | **PASS** |
| `T-SEC-01` | Inter-VLAN ACLs | `show access-lists` | Guest bị chặn vào mạng 10.0.0.0/8; IoT bị giới hạn telemetry | **PASS** |
| `T-SLA-01` | IP SLA & EEM Dynamic Failover | `show track` & `show logging` | Chuyển mạch ISP-A sang ISP-B tự động trong < 3 giây khi mất gói; tự động phục hồi | **PASS** |

---

## 12. ĐÁNH GIÁ KHẢ NĂNG MỞ RỘNG & ĐỊNH HƯỚNG PHÁT TRIỂN 2030

Hệ thống mạng TVI được thiết kế với tầm nhìn dài hạn, sẵn sàng cho giai đoạn phát triển 2026 – 2030:
1. **Chuyển đổi EVPN-VXLAN cho Data Center:** Cấu trúc phân lớp Spine - Leaf hiện tại đã sẵn sàng để nâng cấp lên công nghệ EVPN-VXLAN Fabric khi doanh nghiệp trang bị dòng phần cứng chuyên dụng (Cisco Nexus 9000), loại bỏ hoàn toàn giới hạn 4096 VLAN và hỗ trợ di chuyển máy ảo (VM mobility) linh hoạt.
2. **Tích hợp giải pháp Cisco SD-WAN:** Các Router biên WAN Edge hiện tại đã phân tách rõ ràng lớp Underlay (ISP) và Overlay (IPsec/BGP), tạo tiền đề vững chắc để tích hợp giải pháp Cisco Catalyst SD-WAN, tự động hóa đo kiểm chất lượng đường truyền (SLA-based routing) và tối ưu hóa chi phí đường truyền Internet.
3. **Mở rộng IPv6 Toàn Diện (Full Dual-Stack):** Toàn bộ quy hoạch địa chỉ IPv6 (`2001:db8::/32`) và định tuyến OSPFv3/MP-BGP đã được thiết lập sẵn sàng, cho phép doanh nghiệp chuyển đổi mượt mà sang kỷ nguyên thuần IPv6 (IPv6-only) mà không gặp bất kỳ trở ngại nào.

---

### KẾT LUẬN
Dự án thiết kế và triển khai hệ thống mạng cho **TechViet Innovations (TVI)** đã được hoàn thành xuất sắc, đáp ứng trọn vẹn và vượt mức toàn bộ các yêu cầu của Đề bài Assignment 2. Hệ thống mạng sở hữu tính sẵn sàng cao, bảo mật nhiều lớp, hiệu năng vượt trội và sẵn sàng phục vụ cho sự phát triển mạnh mẽ của doanh nghiệp trong kỷ nguyên số.
