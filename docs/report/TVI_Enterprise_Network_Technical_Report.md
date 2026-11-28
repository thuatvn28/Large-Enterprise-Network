# TECHVIET INNOVATIONS (TVI)
# BÁO CÁO KỸ THUẬT THIẾT KẾ & TRIỂN KHAI HỆ THỐNG MẠNG DOANH NGHIỆP LỚN
## Advanced Enterprise Network Design & Implementation Technical Report

**Dự án:** Thiết Kế & Triển Khai Hạ Tầng Mạng Doanh Nghiệp Đa Chi Nhánh (TVI Enterprise Network)  
**Tổ chức:** TechViet Innovations Corporation  
**Nhóm thực hiện:** Nhóm Kỹ sư Mạng & Hạ tầng TVI  
**Cập nhật:** 2026-11-28
**Phạm vi hiện tại:** Cấu hình thiết kế cho 16 router/switch và topology GNS3 17 node (gồm 1 VPCS). Validator/unit test xác nhận một phần cấu hình và logic offline; chưa xác nhận đầy đủ hành vi runtime.

> [!NOTE]
> **Trạng thái bản nộp:** `technical-report.pdf` chưa được tái xuất từ Markdown hiện tại và đang lỗi thời. Báo cáo Markdown hiện vẫn bằng tiếng Việt; rubric mô tả tiêu chí tiếng Anh, vì vậy cần xác nhận ngôn ngữ được chấp nhận với giảng viên. Runtime chưa được xác minh; xem Mục 11.

---

## MỤC LỤC
1. [Tóm Tắt Điều Hành & Đối Chiếu Bài Toán Doanh Nghiệp (Executive Summary)](#1-tóm-tắt-điều-hành--đối-chiếu-bài-toán-doanh-nghiệp-executive-summary)
2. [Bối Cảnh Doanh Nghiệp, 5 Nhóm Người Dùng & Yêu Cầu Thiết Kế](#2-bối-cảnh-doanh-nghiệp-5-nhóm-người-dùng--yêu-cầu-thiết-kế)
3. [Kiến Trúc Mạng Tổng Thể, Phân Tầng & Ranh Giới Hạ Tầng](#3-kiến-trúc-mạng-tổng-thể-phân-tầng--ranh-giới-hạ-tầng)
4. [Kế Hoạch Định Địa Chỉ IP (IPv4 VLSM, IPv6 Hierarchical & IP Services)](#4-kế-hoạch-định-địa-chỉ-ip-ipv4-vlsm-ipv6-hierarchical--ip-services)
5. [Thiết Kế Chuyển Mạch Lớp 2 & Dự Phòng Gateway (L2 & FHRP)](#5-thiết-kế-chuyển-mạch-lớp-2--dự-phòng-gateway-l2--fhrp)
6. [Hạ Tầng Data Center Fabric (Spine - Leaf) & Định Tuyến Underlay (OSPF)](#6-hạ-tầng-data-center-fabric-spine---leaf--định-tuyến-underlay-ospf)
7. [Định Tuyến WAN Đa Nhà Mạng (Dual-ISP eBGP) & IP SLA/EEM Failover](#7-định-tuyến-wan-đa-nhà-mạng-dual-isp-ebgp--ip-slaeem-failover)
8. [Mạng Riêng Ảo Liên Chi Nhánh (Full-Mesh GRE/IPsec VTI Overlay)](#8-mạng-riêng-ảo-liên-chi-nhánh-full-mesh-greipsec-vti-overlay)
9. [An Ninh Mạng Chiều Sâu, NAT/PAT & Chất Lượng Dịch Vụ (Security & QoS)](#9-an-ninh-mạng-chiều-sâu-natpat--chất-lượng-dịch-vụ-security--qos)
10. [Tự Động Hóa Vận Hành (Python IaC) & Công Cụ Mô Phỏng NOC](#10-tự-động-hóa-vận-hành-python-iac--công-cụ-mô-phỏng-noc)
11. [Kết Quả Kiểm Thử Thực Nghiệm, CLI Evidence & Đánh Giá Failover](#11-kết-quả-kiểm-thử-thực-nghiệm-cli-evidence--đánh-giá-failover)
12. [Đối Chiếu Khoảng Trống Kiến Trúc (Gap Analysis) & Lộ Trình 2030](#12-đối-chiếu-khoảng-trống-kiến-trúc-gap-analysis--lộ-trình-2030)
13. [Thách Thức Kỹ Thuật & Giải Pháp Khắc Phục (Challenges & Solutions)](#13-thách-thức-kỹ-thuật--giải-pháp-khắc-phục-challenges--solutions)

---

## 1. TÓM TẮT ĐIỀU HÀNH & ĐỐI CHIẾU BÀI TOÁN DOANH NGHIỆP (EXECUTIVE SUMMARY)

**TechViet Innovations (TVI)** đang thực hiện chuyển đổi số trên quy mô ba vùng địa lý: **Trụ sở chính & Data Center TP.HCM** (2.000+ nhân sự), **Phân viện R&D Hà Nội** (1.500+ kỹ sư AI/phần mềm) và **Trung tâm Logistics Đà Nẵng** (500+ nhân sự và 16.000+ cảm biến IoT/AGV). Hạ tầng cũ dạng phẳng (flat network) và Hub-and-Spoke truyền thống gây tắc nghẽn lưu lượng Internet qua trụ sở chính, dễ phát sinh bão broadcast và thiếu phân tách an ninh cho khối khách vãng lai cũng như thiết bị kho thông minh.

### Giá trị kinh doanh và định hướng kiến trúc
- **Tối ưu trải nghiệm ứng dụng Cloud & Hybrid Work:** Triển khai cơ chế thoát Internet trực tiếp tại từng chi nhánh (**Direct Internet Breakout**) kết hợp đường truyền dự phòng hai nhà mạng, loại bỏ độ trễ do đi vòng về TP.HCM, đồng thời thiết lập đường hầm mã hóa trực tiếp giữa 3 chi nhánh để đồng bộ dữ liệu R&D và kho vận.
- **Nâng cao độ tin cậy vận hành lõi:** Loại bỏ điểm lỗi đơn tại tầng phân phối/lõi của từng văn phòng bằng cặp switch chạy song song, chia tải lưu lượng đồng thời giúp tối ưu chi phí đầu tư thiết bị thay vì để thiết bị dự phòng ở trạng thái nhàn rỗi.
- **Giảm thiểu rủi ro an ninh nội bộ và tự động hóa:** Áp dụng phân vùng mạng theo vai trò nghiệp vụ (tài chính, kỹ thuật, thoại, khách, IoT, quản trị) và chuẩn hóa quy trình cấu hình/sao lưu bằng Python để giảm sai sót thủ công khi mở rộng lên 10.000+ nhân sự vào năm 2030.

### Ma trận đối chiếu Bài toán Doanh nghiệp $\rightarrow$ Giải pháp Kỹ thuật
| Vấn đề Doanh nghiệp | Nguyên nhân ở Hạ tầng Cũ | Giải pháp Kỹ thuật Đã Triển Khai | Phạm vi Xác thực Hiện tại |
|---|---|---|---|
| **Nghẽn cổ chai & độ trễ SaaS/liên site** | Lưu lượng chi nhánh phải đi vòng về HQ | Cấu hình dự kiến: Dual-ISP eBGP + GRE/IPsec | Chưa xác minh runtime; evidence cũ có peer/tunnel endpoint không khớp cấu hình |
| **Bão Broadcast & rủi ro gián đoạn LAN** | Mạng phẳng, không kiểm soát Root Bridge | Cấu hình VLAN, LACP, HSRPv2, Rapid-PVST+, BPDU Guard | Validator tĩnh PASS; cần xác minh trạng thái thiết bị từ lab hiện tại |
| **Rủi ro từ Guest, IoT & Rogue DHCP** | Chỉ kiểm soát ở biên (perimeter-only) | Cấu hình `ACL-GUEST-IN`, `ACL-IOT-IN`, DHCP Snooping, DAI, Port Security, SSHv2 VTY | Static checks; chưa có kiểm thử traffic runtime |
| **Suy giảm chất lượng thoại VoIP** | Không phân loại lưu lượng trên WAN | Cấu hình QoS MQC (LLQ 20% Voice, 30% Video, 5% Signal) | Chưa có packet counters runtime; xem giới hạn ở Mục 9.3 |
| **Vận hành CLI thủ công rời rạc** | Thiếu chuẩn hóa và kiểm tra sau thay đổi | Python Netmiko, inventory ngoài, backup, kiểm thử mock | Unit test offline; cần chạy thật trên 16 router/switch |

---

## 2. BỐI CẢNH DOANH NGHIỆP, 5 NHÓM NGƯỜI DÙNG & YÊU CẦU THIẾT KẾ

### 2.1. Quy mô và đặc thù từng địa điểm
| Địa điểm | Vai trò & ASN | Quy mô hiện tại | Mục tiêu 2030 | Yêu cầu kỹ thuật đặc thù |
|---|---|---|---|---|
| **TP. Hồ Chí Minh** | HQ & Data Center (`AS 65010`) | 2.000+ users, 1.000+ DC nodes | 5.000+ users | Spine–Leaf Fabric, dịch vụ tập trung AD/DNS/DHCP (`10.10.32.10–11`) |
| **Hà Nội** | Phân viện R&D (`AS 65020`) | 1.500+ engineers, AI Cluster | 3.500+ users | Dải IP `/19` (8.190 host), kết nối trực tiếp tới HQ & Đà Nẵng |
| **Đà Nẵng** | Trung tâm Logistics (`AS 65030`) | 500+ staff, 16.000+ IoT | 1.500+ staff, 30k+ IoT | Subnet `/18` (16.382 host) cho RFID/AGV; cô lập chặt VLAN IoT |

### 2.2. Đối chiếu 5 nhóm người dùng mục tiêu (Target Users)
1. **Executives & Finance (`VLAN 10`):** Yêu cầu mức độ bảo mật và toàn vẹn dữ liệu cao; HSRP Active đặt trên `HCMC-CORE-SW01`, lưu lượng liên chi nhánh mã hóa IPsec AES-256.
2. **R&D Engineers (`VLAN 20`, `VLAN 80`):** Cần băng thông lớn cho cụm AI Compute và truy cập máy chủ Data Center HQ qua `Tunnel12`.
3. **Logistics & Warehouse Operations (`VLAN 30`, `VLAN 70`):** Vận hành xe nâng tự hành (AGV) và máy quét RFID cần phân tách khỏi mạng nhân viên; chặn ra Internet trực tiếp trong `ACL-NAT-PERMIT` và chỉ cho phép telemetry (`MQTT 1883/8883`, `HTTPS 443`) về Data Center qua `ACL-IOT-IN`.
4. **Remote Workforce (Nhân sự làm việc từ xa):** Đề bài đặt mục tiêu chuyển dịch từ VPN truyền thống sang **ZTNA/SASE**. Trong phạm vi lab Cisco vIOS hiện tại chưa có appliance ZTNA/SASE, nên thiết kế giữ dự phòng vùng dịch vụ biên và trình bày lộ trình tích hợp ở Mục 12.
5. **Guests & Visitors (`VLAN 60`):** Chỉ được cấp IP qua DHCP, phân giải DNS và truy cập Internet qua NAT Overload; bị chặn toàn bộ lưu lượng vào `10.0.0.0/8`.

---

## 3. KIẾN TRÚC MẠNG TỔNG THỂ, PHÂN TẦNG & RANH GIỚI HẠ TẦNG

Hệ thống tách biệt rõ **Miền L2 Campus**, **Lớp Underlay IGP (OSPF Area 0 nội bộ từng site)** và **Lớp Overlay liên site (eBGP trên GRE/IPsec VTI)**. Hai sơ đồ kiến trúc đầy đủ (gồm Interface ID, VLAN, IP subnet và điểm phân định ISP Demarcation) được xuất trực tiếp từ [logical-topology.drawio](../02-network-design/logical-topology.drawio) và [physical-topology.drawio](../02-network-design/physical-topology.drawio) và nhúng bên dưới:

### 3.1. Sơ đồ Logical Topology (L3 / Routing / Overlay / VLANs)
![TVI Logical Topology](../02-network-design/logical-topology.svg)

### 3.2. Sơ đồ Physical Topology (Interface Wiring / LACP / Redundancy)
![TVI Physical Topology](../02-network-design/physical-topology.svg)

```mermaid
flowchart TD
    subgraph WAN_INTERNET["Hạ Tầng Internet Giả Lập (Underlay)"]
        ISPA["ISP-A-RTR01 (AS 65101)"] <---> ISPB["ISP-B-RTR01 (AS 65102)"]
    end

    subgraph HQ_HCMC["Trụ Sở Chính TP.HCM (AS 65010)"]
        HCMC_EDGE["HCMC-EDGE-RTR01"]
        HCMC_CORE1["HCMC-CORE-SW01"] <=== Po1 ===> HCMC_CORE2["HCMC-CORE-SW02"]
        HCMC_SPINE["HCMC-DC-SPINE01"]
        HCMC_LEAF["HCMC-DC-LEAF01"]
        HCMC_ACC["HCMC-ACC-SW01"]
        HCMC_SRV["HQ-SERVICES-SRV01\n(VPCS placeholder; DHCP/DNS not running)"]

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

    HCMC_EDGE <-. GRE/IPsec Tun12 .-> HN_EDGE
    HCMC_EDGE <-. GRE/IPsec Tun13 .-> DN_EDGE
    HN_EDGE <-. GRE/IPsec Tun23 .-> DN_EDGE
```

### Đánh giá tính dự phòng và các Điểm Lỗi Đơn (SPOF) còn tồn tại trong Lab
Để đảm bảo tính trung thực kỹ thuật, báo cáo **không** tuyên bố "loại bỏ 100% SPOF". Thay vào đó:
- **Đã có dự phòng:** Cặp Core Switch tại mỗi site (`CORE-SW01`/`SW02`), liên kết liên Core (`LACP Po1`), Gateway người dùng (`HSRPv2`), và hai đường truyền WAN (`ISP-A`/`ISP-B`).
- **Điểm lỗi đơn (SPOF) còn lại trong phạm vi Lab (17 node):** Mỗi site chỉ có **01 Edge Router**, **01 Access Switch**; Data Center HQ có **01 Spine**, **01 Leaf**. Node có nhãn `HQ-SERVICES-SRV01` trong project là VPCS, không phải máy chủ dịch vụ và không chạy DHCP/DNS. Trong triển khai thực tế (Production), các thành phần mạng cần nhân đôi; lab hiện còn thiếu server VM, DHCP failover và server/access redundancy.

---

## 4. KẾ HOẠCH ĐỊNH ĐỊA CHỈ IP (IPv4 VLSM, IPv6 HIERARCHICAL & IP SERVICES)

Tài liệu quy hoạch gốc được lưu tại [vlan-allocation.md](../03-ip-addressing/vlan-allocation.md), [ipv4-subnetting.xlsx](../03-ip-addressing/ipv4-subnetting.xlsx) và [ipv6-addressing.xlsx](../03-ip-addressing/ipv6-addressing.xlsx).

### 4.1. Phân bổ phân cấp IPv4 (`10.0.0.0/8`) & Biện minh kích thước Prefix
Mỗi site được cấp một khối `/16` để thực hiện **Route Summarization** gọn nhẹ tại WAN Edge:
- `10.10.0.0/16` (HCMC) | `10.20.0.0/16` (Hà Nội) | `10.30.0.0/16` (Đà Nẵng)
- `10.253.0.0/16` (IPsec Tunnel `/30`) | `10.254.0.0/16` (Loopback0 `/32`) | `10.255.0.0/16` (P2P Transit `/30`)

**Giải thích kích thước subnet (Capacity Planning tới 2030):**
- *Hà Nội `VLAN 20` (1.500 kỹ sư hiện tại $\rightarrow$ cấp `/19` = 8.190 hosts):* Nếu cấp `/21` (2.046 hosts), khi Hà Nội mở rộng lên 3.500+ kỹ sư và các máy ảo/container lab R&D (trung bình 2–3 IP/kỹ sư) vào năm 2030 sẽ cạn địa chỉ và buộc phải re-IP toàn site. Cấp `/19` nằm trong block `10.20.0.0/16` giúp dự phòng tăng trưởng 4–5 lần mà vẫn gọn trong một khối tóm tắt duy nhất.
- *Đà Nẵng `VLAN 30` (500 nhân viên $\rightarrow$ cấp `/20` = 4.094 hosts) & `VLAN 70` (16.000 IoT $\rightarrow$ cấp `/18` = 16.382 hosts):* Kho Đà Nẵng có tỷ lệ thiết bị tự động hóa và nhân sự vận hành ca kíp tăng nhanh; việc cấp `/20` cho `LOGISTICS_OPS` và `/18` cho `IOT_WAREHOUSE` đảm bảo đủ không gian cho 16.000+ cảm biến/RFID hiện tại và mở rộng tới 2030 mà không chồng lấn.

### 4.2. Bảng phân bổ VLAN & Subnet IPv4 VLSM
| Site | VLAN | Tên VLAN | Subnet IPv4 | Gateway VIP (.1) | Usable Hosts | Mục đích |
|---|---:|---|---|---|---:|---|
| **HQ HCMC** | 10 | `EXEC_FINANCE` | `10.10.48.0/24` | `10.10.48.1` | 254 | Ban Lãnh đạo & Tài chính |
| | 40 | `CORP_USERS` | `10.10.0.0/19` | `10.10.0.1` | 8.190 | Nhân viên văn phòng |
| | 50 | `VOICE` | `10.10.40.0/23` | `10.10.40.1` | 510 | Điện thoại IP VoIP |
| | 60 | `GUEST` | `10.10.42.0/23` | `10.10.42.1` | 510 | Khách vãng lai (Cách ly) |
| | 70 | `IOT` | `10.10.36.0/22` | `10.10.36.1` | 1.022 | Thiết bị IoT tòa nhà |
| | 80 | `SERVER_DC` | `10.10.32.0/22` | `10.10.32.1` | 1.022 | Cụm máy chủ Data Center |
| | 99 | `MANAGEMENT` | `10.10.44.0/24` | `10.10.44.1` | 254 | Quản trị thiết bị (OAM) |
| **Hà Nội** | 20 | `RND_ENGINEERING`| `10.20.0.0/19` | `10.20.0.1` | 8.190 | Kỹ sư R&D & AI Lab |
| | 50 | `VOICE` | `10.20.40.0/23` | `10.20.40.1` | 510 | Điện thoại VoIP |
| | 60 | `GUEST` | `10.20.42.0/23` | `10.20.42.1` | 510 | Khách vãng lai (Cách ly) |
| | 70 | `IOT` | `10.20.36.0/22` | `10.20.36.1` | 1.022 | Cảm biến phòng thí nghiệm |
| | 80 | `SERVER_AI` | `10.20.32.0/22` | `10.20.32.1` | 1.022 | Cụm máy chủ AI Compute |
| | 99 | `MANAGEMENT` | `10.20.44.0/24` | `10.20.44.1` | 254 | Quản trị thiết bị |
| **Đà Nẵng** | 30 | `LOGISTICS_OPS` | `10.30.64.0/20` | `10.30.64.1` | 4.094 | Nhân viên kho vận Logistics |
| | 70 | `IOT_WAREHOUSE` | `10.30.0.0/18` | `10.30.0.1` | **16.382** | Cảm biến, RFID, xe tự hành AGV |
| | 80 | `SERVER_WMS` | `10.30.80.0/22` | `10.30.80.1` | 1.022 | Máy chủ WMS kho |
| | 50 | `VOICE` | `10.30.84.0/23` | `10.30.84.1` | 510 | Điện thoại IP VoIP |
| | 60 | `GUEST` | `10.30.86.0/23` | `10.30.86.1` | 510 | Khách vãng lai (Cách ly) |
| | 99 | `MANAGEMENT` | `10.30.88.0/24` | `10.30.88.1` | 254 | Quản trị thiết bị |
| **Toàn mạng** | 999 | `BLACKHOLE` | — | — | — | Cổng không sử dụng (`shutdown`) |

### 4.3. Quy hoạch địa chỉ IPv6 (`2001:db8::/32`) & Trạng thái Triển khai
Hệ thống sử dụng dải địa chỉ tài liệu chuẩn **RFC 3849 (`2001:db8::/32`)** cho môi trường lab (khi triển khai thực tế sẽ thay bằng dải Global Unicast được APNIC/ISP cấp phát):
- **HQ TP.HCM:** `2001:db8:10::/48` (Mỗi VLAN `x` nhận `2001:db8:10:x::/64`, HSRP6 VIP `::1`)
- **Hà Nội:** `2001:db8:20::/48` | **Đà Nẵng:** `2001:db8:30::/48`
- **Transit P2P:** `2001:db8:ffff::/48` (`/127` theo RFC 6164) | **Loopback:** `2001:db8:fffe::/64` (`/128`) | **Overlay:** `2001:db8:fffd::/64` (`/127`)
- **Trạng thái thực tế trong cấu hình:** Các file `.cfg` tại `configurations/` đã bật `ipv6 unicast-routing`, cấu hình `ipv6 address`, `standby <grp> ipv6` trên SVI và `ipv6 router ospf 1` (OSPFv3) trên Edge/Core nội bộ; tuy nhiên bộ evidence `evidence/verification/` hiện tại mới thu thập kiểm chứng cho mặt phẳng IPv4, chưa có log kiểm chứng ping/route IPv6 riêng.

### 4.4. Thiết kế dịch vụ IP tập trung (chưa triển khai runtime)
- Kế hoạch địa chỉ dành `10.10.32.10` cho DHCP và `10.10.32.11` cho DNS; các scope tham khảo trong [central-dhcp-services.cfg](../../configurations/shared/services/central-dhcp-services.cfg) dùng cú pháp Cisco IOS, không phải cấu hình cho VPCS/Linux.
- Các SVI có cấu hình `ip helper-address 10.10.32.10`, nhưng project GNS3 hiện chỉ có một node VPCS mang nhãn `HQ-SERVICES-SRV01`; VPCS không cung cấp DHCP/DNS server. Do đó DHCP, DNS và relay **chưa thể coi là hoạt động**. Cần thêm một service VM/appliance hỗ trợ, gán vào VLAN 80, rồi chạy kiểm thử lease và DNS từ client tại HQ/branch.

---

## 5. THIẾT KẾ CHUYỂN MẠCH LỚP 2 & DỰ PHÒNG GATEWAY (L2 & FHRP)

### 5.1. Liên kết gộp kênh LACP Port-Channel (`Po1`)
Tại cả 3 site, cặp Core switch kết nối liên kết ngang bằng **LACP 802.3ad (`channel-group 1 mode active`)** qua 2 cổng vật lý đóng gói `802.1Q Trunk`, đạt trạng thái **`Po1(SU)`** với cả hai cổng thành viên ở cờ **`(P)`**.

### 5.2. Dự phòng Gateway HSRPv2 Chia Tải Hoạt Động (Active/Standby Load Sharing)
| Site | CORE-SW01 Giữ ACTIVE (Pri 110, Preempt) | CORE-SW02 Giữ ACTIVE (Pri 110, Preempt) |
|---|---|---|
| **TP.HCM** | VLAN `10, 40, 60, 80` | VLAN `50, 70, 99` |
| **Hà Nội** | VLAN `20, 80` | VLAN `50, 60, 70, 99` |
| **Đà Nẵng** | VLAN `70` (16K IoT Warehouse) | VLAN `30, 50, 60, 80, 99` |

*Lưu ý về Timer HSRP:* Cấu hình sử dụng **timer mặc định của Cisco HSRPv2 (Hello 3 giây / Hold 10 giây)** và có bật `preempt` trên thiết bị ưu tiên (`priority 110`).

### 5.3. Đồng bộ Rapid-PVST+ với HSRP Root Bridge & Hardening L2
- Mỗi Core Switch giữ vai trò **`spanning-tree vlan <active-list> root primary`** cho các VLAN mà nó làm HSRP Active, và `root secondary` cho phần còn lại, tránh gói tin đi vòng qua `Po1`.
- Bảo mật cổng Access (`HCMC-ACC-SW01`, `HANOI-ACC-SW01`, `DANANG-ACC-SW01`): bật **DHCP Snooping** (chỉ `trust` cổng Uplink Trunk), **Dynamic ARP Inspection (DAI)**, **Port Security**, **PortFast**, **BPDU Guard** và đưa cổng dư vào **VLAN 999 (`BLACKHOLE`)** ở trạng thái `shutdown`.

---

## 6. HẠ TẦNG DATA CENTER FABRIC (SPINE - LEAF) & ĐỊNH TUYẾN UNDERLAY (OSPF)

- **Kiến trúc Spine–Leaf tại HQ:** `HCMC-DC-SPINE01` (`10.254.10.4`) nối 2 uplink L3 `/30` lên `HCMC-CORE-SW01` (`10.255.11.0/30`) và `HCMC-CORE-SW02` (`10.255.11.4/30`); `HCMC-DC-LEAF01` (`10.254.10.5`) nối downlink L3 `/30` với Spine (`10.255.12.0/30`). Toàn bộ dùng cổng định tuyến L3 (`no switchport`, `ip ospf network point-to-point`), loại bỏ STP trong Data Center.
- **Thông số hội tụ OSPF Underlay:** Sử dụng **OSPFv2 Area 0** với timer mặc định (**Hello 10s / Dead 40s**); chế độ `point-to-point` giúp bỏ qua thời gian chờ bầu chọn DR/BDR (40s) khi khởi tạo adjacency, tuy nhiên chưa cấu hình BFD hay fast-hello nên không đưa ra tuyên bố hội tụ dưới 1 giây khi đứt link không mất carrier.
- **Ranh giới bảo mật OSPF:** Toàn bộ WAN Edge Router bật `passive-interface default`, chỉ mở `no passive-interface Gi0/0` và `Gi0/3` về phía Core Switch nội bộ, ngăn rò rỉ bản tin OSPF Hello ra ISP và Tunnel.

---

## 7. ĐỊNH TUYẾN WAN ĐA NHÀ MẠNG (DUAL-ISP eBGP) & IP SLA/EEM FAILOVER

### 7.1. Chính sách eBGP Inbound & Outbound
- **Inbound (`LOCAL_PREFERENCE`):** Route-map `RM-ISP-A-IN` gán `local-preference 150` cho `0.0.0.0/0` từ ISP-A (`AS 65101`), trong khi ISP-B (`AS 65102`) dùng mặc định `100`.
- **Lưu ý về Outbound Prefix (`10.x.0.0/16`) & Rủi ro rò rỉ định tuyến:** Trong cấu hình lab giả lập, các WAN Edge quảng bá prefix tổng hợp `/16` nội bộ ra ISP-A/ISP-B (sử dụng dải private RFC 1918 và ASN private). Do đó, chính sách Inbound từ ISP **chỉ được phép nhận `0.0.0.0/0`** (`PL-DEFAULT-ONLY`) và từ chối mọi prefix `10.0.0.0/8` từ ISP; nếu không, lưu lượng liên site giữa Hà Nội và TP.HCM có thể học đường đi không mã hóa qua ISP thay vì qua IPsec Tunnel. Trong môi trường Internet thật, doanh nghiệp chỉ quảng bá dải Public IP (PI/PA) thay cho `10.x.0.0/16`.

### 7.2. Timer IP SLA + EEM (ước lượng cấu hình, chưa đo runtime)
Trong [HCMC-EDGE-RTR01-advanced-ipsla.cfg](../../configurations/hq-hcmc/wan/HCMC-EDGE-RTR01-advanced-ipsla.cfg):
- Cấu hình đặt probe `icmp-echo 10.255.1.2` với tần suất 3 giây và `delay down 6 up 9`; đây là cơ sở để ước lượng detection, không phải số đo.
- Thời gian hội tụ cần được xác nhận bằng log và ping liên tục khi đường ISP thật sự bị ngắt. Evidence hiện có ghi sự kiện failover mô phỏng, không chứng minh kết quả lab.

---

## 8. MẠNG RIÊNG ẢO LIÊN CHI NHÁNH (FULL-MESH GRE/IPSEC VTI OVERLAY)

### 8.1. Thông số cấu hình thực tế trên Edge Routers
Theo [HCMC-EDGE-RTR01.cfg](../../configurations/hq-hcmc/wan/HCMC-EDGE-RTR01.cfg), mạng Overlay liên chi nhánh sử dụng **GRE over IPsec (Tunnel Protection)** kết hợp **eBGP Overlay** (`AS 65010` – `AS 65020` – `AS 65030`) trên 3 đường hầm `Tunnel12` (`10.253.12.0/30`), `Tunnel13` (`10.253.13.0/30`), `Tunnel23` (`10.253.23.0/30`):
- **IKEv2 Proposal:** `encryption aes-cbc-256`, `integrity sha256`, `group 14` (2048-bit MODP).
- **IPsec Transform-Set:** `esp-aes 256 esp-sha256-hmac`, `mode tunnel`.

### 8.2. Giới hạn thiết kế khi ISP-A gặp sự cố (Overlay Dependency)
> [!IMPORTANT]
> Trong cấu hình hiện tại (`HCMC-EDGE-RTR01.cfg`), `Tunnel12`, `Tunnel13` và `Tunnel23` đang gắn `tunnel source 10.255.1.1` (cổng `Gi0/1` phía ISP-A) và `tunnel destination` là IP cổng `Gi0/1` của site đối tác (`10.255.2.1`, `10.255.3.1`). Do đó, **khi ISP-A tại một site bị đứt, lưu lượng Internet của site đó chuyển sang ISP-B thành công, nhưng các đường hầm GRE/IPsec gắn trên `Gi0/1` cũng sẽ mất kết nối**. Để Overlay sống sót qua sự cố ISP-A trong thực tế, cần dùng `Loopback` (quảng bá qua cả 2 ISP) làm tunnel source/destination hoặc cấu hình cặp tunnel dự phòng thứ hai qua `Gi0/2` (ISP-B).

---

## 9. AN NINH MẠNG CHIỀU SÂU, NAT/PAT & CHẤT LƯỢNG DỊCH VỤ (SECURITY & QOS)

### 9.1. NAT Overload & VPN NAT Exemption
Trên cả 3 Edge Router, `ACL-NAT-PERMIT` từ chối NAT cho lưu lượng nội bộ `10.0.0.0/8` đi vào IPsec Tunnel, cho phép PAT ra Internet đối với VLAN nhân viên/lãnh đạo/khách qua `RM-NAT-ISP-A` (`Gi0/1`) và `RM-NAT-ISP-B` (`Gi0/2`), đồng thời chặn `VLAN 70` (IoT) và `VLAN 99` (Management) ra Internet.

### 9.2. Phân tách vùng (Inter-VLAN ACL) & Hardening VTY
- **`ACL-GUEST-IN` (SVI VLAN 60):** Cho phép DHCP/DNS, chặn toàn bộ `10.0.0.0/8`.
- **`ACL-IOT-IN` (SVI VLAN 70):** Cách ly khỏi mạng nhân viên/tài chính/quản trị; chỉ mở `MQTT (1883/8883)` và `HTTPS (443)` về cụm `SERVER_DC`.
- **`ACL-MGMT-PROTECT` (VTY 0 4):** Chỉ cho phép SSHv2 từ dải `VLAN 99` Management; vô hiệu hóa Telnet/HTTP.

### 9.3. Chính sách QoS MQC (`PM-WAN-EDGE-QOS`) & Giới hạn hiện tại
- **Đã cấu hình:** Trên cổng WAN egress (`Gi0/1`, `Gi0/2`), policy `PM-WAN-EDGE-QOS` phân loại theo DSCP/ACL: `CM-VOICE` (`dscp ef`, `priority percent 20`), `CM-SIGNAL` (`dscp cs3`, `bandwidth percent 5`), `CM-VIDEO` (`dscp af31`, `bandwidth percent 30`) và `class-default` (`fair-queue`).
- **Giới hạn đã nhận diện:** (1) Chưa cấu hình **Trust Boundary / Ingress Marking** tại Access Switch (mới match DSCP/ACL tại WAN Edge); (2) Chưa có **Parent Shaper** (`shape average`) trên cổng `GigabitEthernet` 1 Gbps nên trong điều kiện lab vIOS không tạo tải bão hòa sẽ chưa phát sinh hàng đợi/drop thực tế (log `07_phase4_qos_policy_maps.txt` cho thấy policy đã gắn nhưng chưa ghi nhận packet drops); và (3) `priority percent 20` trên Cisco IOS vừa bảo vệ độ trễ vừa áp mức police trần 20% khi nghẽn.

---

## 10. TỰ ĐỘNG HÓA VẬN HÀNH (PYTHON IAC) & CÔNG CỤ MÔ PHỎNG NOC

### 10.1. Hệ thống Python Netmiko Automation (`automation/`)
- **Inventory ([inventory.yaml](../../automation/inventory/inventory.yaml)):** Khai báo 16 router/switch, không chứa mật khẩu plaintext; thông tin xác thực lấy từ biến môi trường hoặc prompt bảo mật.
- **Provisioning ([auto_provision.py](../../automation/scripts/auto_provision.py)):**
  - Hỗ trợ `--dry-run` và `--device`; chỉ gửi phần cấu hình còn thiếu dựa trên `show running-config`.
  - Backup cấu hình/interface trước và sau khi thay đổi; lỗi truy cập thiết bị được báo thay vì tạo fallback giả.
  - Đẩy đầy đủ baseline chuẩn Bước 9: **AAA** (`aaa new-model`, `aaa authentication login default local`), **`banner motd`**, `ntp server`, `logging host` (Syslog), `exec-timeout` trên VTY, tự động **phân tách theo vai trò** (chỉ đẩy danh sách 10 VLAN chuẩn lên Core/Access Switch, không đẩy lên L3 Edge Router), gọi `save_config()` lưu startup-config và ghi nhật ký vào `automation/logs/automation.log`.
- **Backup & che giấu thông tin nhạy cảm ([backup_configs.py](../../automation/scripts/backup_configs.py)):** Backup qua Netmiko bằng output live, mask password/secret/PSK và báo lỗi nếu không truy cập thiết bị; không fallback sang file cấu hình trong repo. Backup đã mask không thể restore trực tiếp nếu chưa đưa lại khóa/secret an toàn.

### 10.2. NOC Interactive Dashboard (`automation/dashboard/index.html`)
> [!NOTE]
> Dashboard tại [index.html](../../automation/dashboard/index.html) là **công cụ mô phỏng tương tác (Client-side Simulator)** phục vụ thuyết trình trực quan kịch bản sự cố (chuyển mạch đa site, link flap, tắc nghẽn WAN, Path Trace và Terminal mô phỏng lệnh `show` đồng bộ với `simState`), **không phải** số liệu telemetry trực tiếp từ GNS3.

---

## 11. TRẠNG THÁI KIỂM THỬ VÀ EVIDENCE (CHƯA ĐỦ ĐIỀU KIỆN XÁC NHẬN RUNTIME)

### 11.1. Sai lệch giữa evidence cũ và cấu hình hiện tại
- `01_wan_ebgp_summary.txt` ghi ISP peer/ASN `10.255.1.1`/AS `65100` và `10.255.1.5`/AS `65101`; cấu hình hiện tại dùng `10.255.1.2`/AS `65101` và `10.255.1.6`/AS `65102`. Log cũ không xác nhận phiên BGP hiện tại.
- `02_ipsec_vti_fullmesh.txt` ghi tunnel peer `10.255.2.2`/`10.255.3.2`; cấu hình hiện tại dùng edge `10.255.2.1`/`10.255.3.1`. Cần thu output mới từ lab, không sửa log để tạo kết quả mong muốn.
- `06_phase4_nat_pat_statistics.txt` ghi 0 active translations nên không chứng minh PAT truy cập Internet. `07_phase4_qos_policy_maps.txt` không có packet counters nên không chứng minh phân loại/ưu tiên traffic.
- `08_wan_ipsla_eem_failover.txt` ghi rõ “Simulated Failover Event”; không chứng minh shutdown link/gateway trên GNS3. Test failover yêu cầu live query.

### 11.2. Phạm vi test runner
Lần chạy ngày 2026-11-28 của `python testing\run_all_lab_tests.py` đạt **23/30** trong offline audit; 7 kiểm tra thất bại do ping không có evidence, IPsec endpoint và ISP ASN không khớp, failover chỉ là mô phỏng, NAT translations bằng 0, QoS thiếu packet counters và DHCP/DNS server không hiện diện. PASS chỉ xác nhận đầu vào tĩnh/evidence có sẵn, không phải lab runtime.

Lần chạy `python testing\run_all_lab_tests.py --require-live` không tìm thấy console GNS3; **17/30** static/offline checks chạy được và **13 truy vấn live** thất bại vì console thiết bị không khả dụng. Không có live test nào được tính là PASS. Thao tác ngắt link để chứng minh hội tụ cần thực hiện trong lab và lưu output từ trước/trong/sau sự cố.

### 11.3. Bằng chứng còn thiếu trước khi nộp
Cần thu từ lần chạy lab hiện tại: `show ip route`, `show ip bgp summary`, OSPF neighbors, ping/traceroute liên site, DHCP binding/relay từ client, DNS query thành công, ACL hit count, NAT translation sau traffic Internet, QoS packet counters dưới tải và failover khi shutdown core link/gateway hoặc ISP link. Hiện chưa thể kết luận rubric kiểm thử/failover đạt.

---

## 12. ĐỐI CHIẾU KHOẢNG TRỐNG KIẾN TRÚC (GAP ANALYSIS) & LỘ TRÌNH 2030

Đề bài liệt kê một số công nghệ hiện đại mà nền tảng giả lập **Cisco vIOS / vIOS-L2 15.x trên GNS3** không hỗ trợ hoặc vượt quá phạm vi phần cứng lab 16 GB RAM:

| Hạng mục trong Đề bài | Trạng thái trong Lab Hiện tại | Lý do Kỹ thuật & Biện minh | Lộ trình Triển khai Thực tế (2026–2030) |
|---|---|---|---|
| **EVPN-VXLAN Fabric** | Dùng Spine–Leaf L3 OSPF Area 0 | Cisco vIOS-L2 15.2 không hỗ trợ BGP EVPN VTEP control-plane | Nâng cấp phần cứng **Cisco Nexus 9000 / Arista vEOS** kích hoạt MP-BGP EVPN trên nền Underlay P2P sẵn có |
| **SD-WAN & MPLS Underlay** | Dual-ISP eBGP + GRE/IPsec VTI | Tái hiện khái niệm tách Underlay/Overlay trên IOS cổ điển | Triển khai **Cisco Catalyst SD-WAN (vManage/vEdge)** với Application-Aware Routing |
| **ZTNA / SASE & Remote Workforce** | Chưa triển khai trong GNS3 | Thiếu thiết bị cloud broker/IdP trong lab | Tích hợp **Cisco Secure Access / Cloud SASE** xác thực theo danh tính (Zero Trust) cho nhân sự từ xa |
| **NGFW / Zone-Based FW & 802.1X** | Dùng Stateless/Established ACL & Port Security | Giới hạn image L2/L3 vIOS | Bổ sung cặp **NGFW (FTD/Palo Alto)** tại biên và **Cisco ISE (RADIUS/802.1X)** cấp Dynamic VLAN |
| **Wireless (WLC/CAPWAP, Wi-Fi 6/7)** | Mới thiết kế VLAN 60/70/50 | GNS3 không mô phỏng được sóng vô tuyến RF cho AGV | Triển khai cặp **WLC 9800 HA + Access Point Wi-Fi 6E/7** đấu nối vào cổng Access VLAN 30/70 tại kho Đà Nẵng |
| **Throughput 10/40 Gbps tại HQ** | Interface ảo 1 Gbps | Giới hạn giả lập NIC của QEMU vIOS | Chuyển đổi sang đường trục **QSFP28 40G / SFP+ 10G** với tỷ lệ oversubscription $\le$ 4:1 từ Access lên Core |

---

## 13. THÁCH THỨC KỸ THUẬT & GIẢI PHÁP KHẮC PHỤC (CHALLENGES & SOLUTIONS)

1. **Giới hạn tài nguyên QEMU & khởi động đồng loạt 17 node trên GNS3:**  
   *Thách thức:* Khởi động cùng lúc 17 máy ảo vIOS gây nghẽn CPU 100%, dẫn đến treo boot (`Booting Virtio-Block drive`) hoặc mất gói Hello OSPF/LACP giả.  
   *Giải pháp:* Phân tầng khởi động theo nhóm 3–5 thiết bị cách nhau 30 giây, cấp đủ tối thiểu 1024 MB RAM cho vIOS-L2 và 512 MB cho vIOS-L3, đồng thời `shutdown` toàn bộ cổng không sử dụng (đưa vào VLAN 999) để giảm tải CPU nền.

2. **Xung đột giữa NAT Internet và Lưu lượng IPsec Liên Chi Nhánh:**  
   *Thách thức:* Khi bật NAT Overload (`ip nat inside source`) trên `Gi0/1`, các gói tin từ `10.20.0.0/16` (Hà Nội) sang `10.10.0.0/16` (HCMC) bị dịch sang IP công cộng trước khi khớp vào đường hầm VPN, làm hỏng giao tiếp nội bộ.  
   *Giải pháp:* Thiết kế `ACL-NAT-PERMIT` đặt dòng `deny ip 10.x.0.0 0.0.255.255 10.0.0.0 0.255.255.255` lên đầu danh sách để miễn trừ NAT (VPN NAT Exemption) cho toàn bộ lưu lượng nội bộ trước khi `permit` ra Internet.

3. **Chệch đường đi L2/L3 giữa Spanning Tree và HSRP Gateway:**  
   *Thách thức:* Nếu STP Root Bridge và HSRP Active nằm trên hai Core Switch khác nhau, gói tin từ Access đi lên Core 1 rồi phải băng qua đường liên kết ngang `Po1` sang Core 2 để ra ngoài, gây lãng phí băng thông liên Core.  
   *Giải pháp:* Đồng bộ hóa danh sách VLAN giữa `standby <id> priority 110` và `spanning-tree vlan <id> root primary` trên từng Core Switch, đảm bảo đường đi lên Gateway luôn là 1 hop tối ưu.

4. **Phụ thuộc giữa GRE/IPsec Tunnel Source và Link ISP-A:**  
   *Thách thức:* Khi `Tunnel12/13/23` gắn trực tiếp vào `Gi0/1` (ISP-A), việc mất ISP-A khiến IPsec Overlay cũng sập theo dù ISP-B vẫn hoạt động cho Internet.  
   *Giải pháp:* Nhận diện rõ giới hạn này trong kiểm toán kiến trúc (Mục 8.2) và đề xuất phương án chuyển sang `Loopback` source hoặc Dual-Tunnel qua `Gi0/2` cho pha nâng cấp tiếp theo.

5. **Cân bằng giữa Bảo mật File Backup và Khả năng Khôi phục (Restore):**  
   *Thách thức:* Đề bài cấm tuyệt đối lưu mật khẩu plaintext, nhưng nếu `backup_configs.py` che hết `secret`/`password`/`key` bằng `***MASKED***` thì bản sao lưu không thể nạp thẳng lại khi thay thiết bị.  
   *Giải pháp:* Tách biệt luồng: lưu bản masked trong Git/báo cáo để kiểm toán an toàn, còn bản khôi phục vận hành thực tế lưu trong kho lưu trữ mã hóa nội bộ (Secrets Vault).
