# Phase 4 Design Gate — Security, NAT, QoS & Network Automation
# Cổng Thiết Kế Pha 4 — An Toàn Bảo Mật, NAT, QoS & Tự Động Hóa Mạng

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Security & Hardening, Internet Edge/NAT, QoS, Infrastructure Automation  
**Branch:** `feature/phase0-phase1-network-design`  
**Status:** ✅ DESIGN APPROVED — PENDING LAB EXECUTION  
**Date:** 2026-11-13

---

## 1. Phase 2 & Phase 3 Prerequisite Audit / Kiểm Tra Điều Kiện Tiên Quyết Pha 2 & 3

> [!IMPORTANT]
> **Quy Tắc Trung Thực Kỹ Thuật (Engineering Integrity Gate):**
> Tất cả các kiểm toán cấu hình tĩnh (Static validation) từ Pha 0 đến Pha 3 đều đạt 100% PASS (34/34 dải IP hợp lệ không trùng lặp, 10/10 cấu hình Phase 2 L2 chuẩn, 13/13 cấu hình Phase 3 OSPF/BGP/IPsec chuẩn).
> Tuy nhiên, do chưa thực thi trên phòng Lab giả lập thực tế (EVE-NG/GNS3/CML), trạng thái runtime của Pha 2 và Pha 3 được ghi nhận chính xác là **NOT RUN – LAB REQUIRED**. Cấu hình Phase 4 được thiết kế hoàn chỉnh dựa trên nguồn chuẩn (Single Source of Truth) nhưng kết quả runtime động của Phase 4 cũng sẽ mang trạng thái `NOT RUN – LAB REQUIRED`.

### 1.1. Bảng Kiểm Toán Tiên Quyết

| Hạng mục kiểm tra | Trạng thái Tĩnh (Static) | Trạng thái Động (Runtime) | Ghi chú & Phụ thuộc kỹ thuật |
|---|---|---|---|
| **VLAN Database & L2 Trunks** | ✅ PASS (10 VLANs đồng bộ) | ⏳ NOT RUN – LAB REQUIRED | Cần EVE-NG kiểm tra STP Root & LACP Port-Channel 1 |
| **HSRPv2 Gateway Redundancy** | ✅ PASS (VIP .1, Pri .2, Sec .3) | ⏳ NOT RUN – LAB REQUIRED | Kiểm tra Active/Standby state chuyển mạch thực tế |
| **DHCP Services & Central Relay** | ✅ PASS (Helper 10.10.32.10) | ⏳ NOT RUN – LAB REQUIRED | Cần server DHCP cấp IP thực tế cho client tại nhánh |
| **OSPFv2 / OSPFv3 Transit Links** | ✅ PASS (9 links P2P, Area 0) | ⏳ NOT RUN – LAB REQUIRED | Kiểm tra trạng thái OSPF FULL trên 9 liên kết /30 |
| **WAN eBGP Dual-Homed ISP** | ✅ PASS (AS 65010/20/30 ↔ 65101/02)| ⏳ NOT RUN – LAB REQUIRED | Xác nhận nhận Default route và Local-Pref 150/100 |
| **GRE over IPsec Overlay Tunnels** | ✅ PASS (3 full-mesh tunnels) | ⏳ NOT RUN – LAB REQUIRED | Kiểm tra IKEv2 Phase 1 SA & IPsec Phase 2 SA |
| **Inter-Site Overlay eBGP** | ✅ PASS (TVI-ASNs over 10.253.x.x) | ⏳ NOT RUN – LAB REQUIRED | Kiểm tra trao đổi route 10.10.0.0/16, 10.20.0.0/16, 10.30.0.0/16 |

---

## 2. Phân Tích & Xác Định Giao Diện Mạng, NAT Roles & VPN Exemption

### 2.1. Phân định vai trò NAT Inside / Outside trên các Edge Router

| Router | Inside Interfaces (`ip nat inside`) | Outside Interfaces (`ip nat outside`) | ISP Peers & IP |
|---|---|---|---|
| **`HCMC-EDGE-RTR01`** | `Gi0/0` (To SW01: 10.255.10.2)<br>`Gi0/3` (To SW02: 10.255.10.6) | `Gi0/1` (Primary: 10.255.1.1)<br>`Gi0/2` (Backup: 10.255.1.5) | ISP-A (10.255.1.2)<br>ISP-B (10.255.1.6) |
| **`HANOI-EDGE-RTR01`** | `Gi0/0` (To SW01: 10.255.20.2)<br>`Gi0/3` (To SW02: 10.255.20.6) | `Gi0/1` (Primary: 10.255.2.1)<br>`Gi0/2` (Backup: 10.255.2.5) | ISP-A (10.255.2.2)<br>ISP-B (10.255.2.6) |
| **`DANANG-EDGE-RTR01`** | `Gi0/0` (To SW01: 10.255.30.2)<br>`Gi0/3` (To SW02: 10.255.30.6) | `Gi0/1` (Primary: 10.255.3.1)<br>`Gi0/2` (Backup: 10.255.3.5) | ISP-A (10.255.3.2)<br>ISP-B (10.255.3.6) |

### 2.2. Cơ chế NAT Exemption cho Lưu Lượng VPN Overlay
- **Vấn đề kỹ thuật:** Các gói tin đi giữa các chi nhánh (ví dụ: HCMC `10.10.0.0/16` ↔ Hà Nội `10.20.0.0/16` ↔ Đà Nẵng `10.30.0.0/16`) đi qua Tunnel interfaces (`Tunnel12`, `Tunnel13`, `Tunnel23`).
- **Giải pháp bảo đảm:**
  1. ACL dùng cho NAT overload (`ACL-NAT-INTERNET`) chỉ cho phép dịch địa chỉ khi đích đến **KHÔNG PHẢI** là các dải mạng nội bộ doanh nghiệp (`10.0.0.0/8`).
  2. Bằng cách dùng lệnh `deny ip 10.0.0.0 0.255.255.255 10.0.0.0 0.255.255.255` đứng đầu ACL NAT, toàn bộ lưu lượng liên site và lưu lượng đi vào tunnel sẽ được bỏ qua (exempt), giữ nguyên địa chỉ IP gốc trước khi được đóng gói GRE và mã hóa IPsec ESP.

---

## 3. Khả Năng Tương Thích Của Thiết Bị & Hình Ảnh Giả Lập (Image Compatibility)

Dựa trên kết quả khảo sát từ Pha 0 và tài liệu `protocol-compatibility-matrix.md`:
- **Cisco IOL / vIOS-L3 (Routers):**
  - Hỗ trợ đầy đủ Extended ACLs, Time-based ACLs, Established keywords.
  - Hỗ trợ Dynamic NAT Overload / PAT với route-map và interface tracking.
  - Hỗ trợ MQC (Modular QoS CLI): `class-map`, `policy-map`, `priority` (LLQ), `bandwidth`, `set dscp`.
  - Giới hạn: Không hỗ trợ Zone-Based Policy Firewall (ZFW) nâng cao của dòng c8000v/CSR1000v. *Biện pháp thay thế đã duyệt:* Sử dụng Enterprise Standard Extended ACLs phân tách vùng (Zone-equivalent ACLs).
- **Cisco IOL-L2 / vIOS-L2 (Switches):**
  - Hỗ trợ DHCP Snooping, Dynamic ARP Inspection (DAI), Port Security, Spanning-tree BPDU Guard, Storm Control.
  - Giới hạn: Băng thông vật lý trên ảo hóa là ảo; bộ đếm gói QoS hardware queue không phản ánh độ trễ mili-giây phần cứng ASIC. *Biện pháp thay thế:* Xác minh logic phân loại và gắn nhãn DSCP (Classification & Marking) và bộ đếm policy-map counters.

---

## 4. Các Luồng Dữ Liệu Bảo Mật Chưa Rõ Ràng & Giả Định Thiết Kế (Unresolved Flows)

| Luồng dịch vụ | Hiện trạng trong tài liệu | Giả định thiết kế & Giải pháp an toàn | Trạng thái |
|---|---|---|---|
| **IoT Telemetry Protocols** | Tài liệu chỉ định IoT gửi dữ liệu về Server DC nhưng chưa định nghĩa port | Cho phép gửi MQTT (TCP 1883/8883), CoAP (UDP 5683), HTTPS (TCP 443) về Server DC | Chờ xác nhận chính thức (`NEEDS CONFIRMATION`) |
| **NTP & Syslog Servers** | Chưa cấp IP máy chủ NTP/Syslog chuyên biệt ngoài phạm vi Lab | Trỏ về IP của Central Server DC (`10.10.32.11` / `10.10.32.10`) | Đã định tuyến nội bộ |
| **Voice Call Control (SIP/RTP)** | Chỉ định VoIP cần DSCP EF nhưng chưa có địa chỉ tổng đài IP PBX | Phân bổ dải Voice VLAN 50 độc lập, lọc luồng SIP (UDP/TCP 5060) và RTP (UDP 16384-32767) | Đã quy hoạch |
| **Quản trị In-Band qua SSH** | Cần bảo vệ Control Plane thiết bị mạng | Chỉ cho phép SSH từ dải Management VLAN 99 (`10.x.44.0/24` hoặc `10.x.88.0/24`) và IP của Jump Host / Automation Host | Đã thiết lập |

---

## 5. Kết Luận Cổng Thiết Kế (Gate Decision)

- Cổng thiết kế Phase 4: **CHÍNH THỨC ĐƯỢC PHÊ DUYỆT (APPROVED)**.
- Được phép tiến hành khởi tạo tài liệu thiết kế chi tiết, chính sách an ninh, cấu hình thiết bị add-on, công cụ tự động hóa Python Netmiko và bộ kiểm toán tĩnh `validate_phase4_configs.py`.
