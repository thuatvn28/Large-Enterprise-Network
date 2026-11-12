# Báo Cáo Thẩm Định Cổng Thiết Kế Giai Đoạn 2 (Phase 2 Design Gate Report)

**Thời điểm thực hiện:** 2026-11-12  
**Mục tiêu:** Thẩm định nghiêm ngặt toàn bộ tài liệu Phase 0/1 trước khi sinh cấu hình thiết bị Layer 2 và Dịch vụ IP, tập trung phát hiện các rủi ro về miền quảng bá (broadcast domain), tính khả thi của HSRP/VRRP, dịch vụ DHCP tập trung, tương thích image và tính nhất quán hạ tầng.

---

## 1. Danh Sách Các Tài Liệu Phase 0 / Phase 1 Đã Thẩm Tra

1. `docs/01-requirement-analysis/requirements.md` (RTM & Các điểm mâu thuẫn cần xác nhận)
2. `docs/01-requirement-analysis/protocol-compatibility-matrix.md` (Ma trận tương thích giao thức)
3. `docs/02-network-design/architecture.md` (Kiến trúc phân tầng và chính sách vùng bảo mật)
4. `docs/02-network-design/design-decisions.md` (Nhật ký quyết định thiết kế DEC-01 đến DEC-04)
5. `docs/02-network-design/logical-topology.drawio` & `physical-topology.drawio` (Sơ đồ kết nối)
6. `docs/03-ip-addressing/vlan-allocation.md` (Bảng phân bổ VLAN, Gateway, DHCP Scopes)
7. `docs/03-ip-addressing/ipv4-subnetting.xlsx` & `ipv6-addressing.xlsx` (Bảng tính toán học)
8. `lab/topology/device-inventory.md` (Danh mục thiết bị và sơ đồ nối dây chi tiết)
9. `automation/tools/validate_ip_plan.py` (Script kiểm tra 0% subnet overlapping)

---

## 2. Kết Quả Đánh Giá 6 Rủi Ro Thiết Kế Bắt Buộc (Risk Assessment Gate)

### 2.1. Rủi ro 1: Kích thước Miền Quảng Bá Quá Lớn (Large Broadcast Domains)
- **Hiện trạng:**
  - Da Nang VLAN 70 (`IOT_WAREHOUSE`) được cấp phát `10.30.0.0/18` (16.382 usable hosts).
  - HCMC VLAN 40 và Hanoi VLAN 20 được cấp phát prefix `/19` (8.190 usable hosts).
- **Phân tích rủi ro:**
  - Về mặt lý thuyết địa chỉ IP, `/18` và `/19` đáp ứng trọn vẹn yêu cầu quy mô của đề bài (>10.000 IoT và >4.000 users).
  - Tuy nhiên, về mặt kỹ thuật mạng doanh nghiệp thực tế, **một miền broadcast L2 chứa 16.000 host hoặc 8.000 host sẽ tạo ra nguy cơ nghẽn mạng nghiêm trọng** do ARP broadcasts, DHCP discovery storms, IPv6 Neighbor Discovery (ND) floods, và làm tê liệt các thiết bị IoT vốn có CPU/bộ nhớ hạn chế.
- **Đánh giá thẩm định:** **CẢNH BÁO / ĐẠT CÓ ĐIỀU KIỆN (CONDITIONAL PASS)**
- **Giải pháp kiến trúc chuẩn hóa:**
  - *Không tự ý sửa đổi IP Plan đã duyệt* làm sai lệch tài liệu Phase 1.
  - Trong giai đoạn Phase 2, trên các cổng Access Switch (`DANANG-ACC-SW01`, `HCMC-ACC-SW01`, `HANOI-ACC-SW01`), bắt buộc áp dụng triệt để:
    1. **Storm Control:** Giới hạn broadcast/multicast ở ngưỡng `storm-control broadcast level 1.0`.
    2. **DHCP Snooping & Dynamic ARP Inspection (DAI):** Ngăn chặn ARP floods và rogue DHCP.
    3. **Port Isolation / Private VLAN (hoặc khuyến nghị kiến trúc Target):** Kiến trúc mục tiêu đề xuất chia nhỏ IoT theo warehouse zones (`/24` cho từng Zone A, B, C) nếu giảng viên yêu cầu mở rộng vi phân đoạn.

### 2.2. Rủi ro 2: Mô Hình Sức Chứa (Capacity Model)
- **Hiện trạng:** Các VLAN người dùng, IoT, Voice, Guest, Server và Management được cấp phát độc lập ở cả 3 site.
- **Phân tích:** Tổng dung lượng IPv4 usable tại HQ (>10.000), Hanoi (>10.000), Đà Nẵng (>20.000) hoàn toàn đáp ứng mục tiêu 4.000 user ban đầu và mở rộng 10.000 user năm 2030 mà không gây trùng lấn.
- **Đánh giá thẩm định:** **ĐẠT (PASS)**

### 2.3. Rủi ro 3: Dự Phòng Cổng Mặc Định (First Hop Redundancy - HSRPv2)
- **Hiện trạng:**
  - Tại mỗi site, hệ thống trang bị đúng **hai thiết bị Layer-3 Switch thực tế**:
    - HCMC: `HCMC-CORE-SW01` và `HCMC-CORE-SW02`
    - Hanoi: `HANOI-CORE-SW01` và `HANOI-CORE-SW02`
    - Da Nang: `DANANG-CORE-SW01` và `DANANG-CORE-SW02`
  - Hai Core Switch trong từng cặp được kết nối liên kết ngang qua **LACP Port-Channel 1 (Gi0/1 - Gi0/2)**.
  - Cổng Access Switch được kết nối uplink kép (dual-homed trunk) tới cả Core 1 và Core 2.
  - SVI HSRPv2 được cấu hình chuẩn: Virtual IP `.1`, Core 1 `.2` (Priority 110, preempt), Core 2 `.3` (Priority 100).
- **Đánh giá thẩm định:** **ĐẠT (PASS)** — Không có hiện tượng cấu hình HSRP trên 1 thiết bị đơn lẻ.

### 2.4. Rủi ro 4: Tính Sẵn Sàng Của Dịch Vụ DHCP (DHCP Service Availability)
- **Hiện trạng:**
  - Địa chỉ máy chủ DHCP tập trung được chỉ định là `10.10.32.10` đặt tại Data Center HQ (VLAN 80).
  - Các SVI tại Hanoi và Da Nang cấu hình `ip helper-address 10.10.32.10`.
- **Phân tích rủi ro & Khoảng trống dự phòng:**
  - Hiện tại thiết kế chỉ định nghĩa 1 địa chỉ IP DHCP Server duy nhất (`10.10.32.10`). Nếu liên kết WAN bị đứt hoặc máy chủ này gặp sự cố, các chi nhánh sẽ không thể cấp mới/gia hạn IP cho client khi hết hạn lease.
- **Đánh giá thẩm định:** **CẢNH BÁO KIẾN TRÚC (ARCHITECTURAL GAP / PASS WITH DOCUMENTED LIMITATION)**
- **Xử lý:**
  - *Không tự ý bịa thêm IP DHCP thứ hai* khi đề bài và Phase 1 chưa định nghĩa.
  - Tài liệu hóa rõ trong báo cáo: Dịch vụ DHCP hiện tại là Single Instance tập trung theo yêu cầu đề bài; đề xuất cho Target Architecture là triển khai cặp DHCP Failover (hoặc Local DHCP Fallback pool tại Branch router khi mất kết nối WAN).

### 2.5. Rủi ro 5: Tương Thích Image và Cú Pháp Thiết Bị (Image & Feature Compatibility)
- **Hiện trạng:** Môi trường lab sử dụng Cisco IOL (L2/L3) và Cisco vIOS-L2 (Software version 15.2+).
- **Phân tích cú pháp:**
  - L2 Port-Channel: Cần lệnh `switchport trunk encapsulation dot1q` trước `switchport mode trunk` trên một số phiên bản IOL-L2/vIOS.
  - HSRPv2: Bắt buộc khai báo `standby version 2` trước khi cấu hình group > 255 hoặc cấu hình HSRP IPv6.
  - Rapid-PVST+: Cú pháp chuẩn `spanning-tree mode rapid-pvst`.
- **Đánh giá thẩm định:** **ĐẠT (PASS)** — Cú pháp cấu hình Phase 2 hoàn toàn tương thích và kiểm chứng được trên Cisco IOL / vIOS.

### 2.6. Rủi ro 6: Đánh Giá Tài Nguyên Máy Host (Host Resource Consumption)
- **Hiện trạng:** 16 thiết bị ảo hóa được định lượng tổng cộng ~9.5 GB RAM cho các tiến trình node.
- **Khuyến nghị vận hành:** Để tránh nghẽn I/O hypervisor khi khởi động đồng loạt trên EVE-NG/GNS3, khuyến nghị quy trình khởi động theo 3 chặng (Staged Booting):
  - Chặng 1: Boot cặp Core Switches & Services Server tại HCMC (4 nodes ~3GB RAM).
  - Chặng 2: Boot các Core Switches tại Hanoi và Da Nang + Access Switches (8 nodes ~5GB RAM).
  - Chặng 3: Boot các Edge Routers và ISP (4 nodes ~2GB RAM).
- **Đánh giá thẩm định:** **ĐẠT (PASS)**

---

## 3. Kết Luận Cổng Thiết Kế (Gate Verdict)

- **Trạng thái:** **APPROVED TO PROCEED TO PHASE 2 CONFIGURATION GENERATION**
- **Ràng buộc tuân thủ nghiêm ngặt:**
  1. Giữ nguyên 100% các dải IPv4 VLSM, IPv6, Virtual Gateway `.1`, Primary `.2`, Secondary `.3` đã được phê duyệt ở Phase 1.
  2. Áp dụng cấu hình chuẩn L2/L3: 802.1Q Trunking có danh sách allowed-vlan chặt chẽ, LACP active-active, Rapid-PVST+ root primary/secondary rõ ràng, HSRPv2 preemption, Port-security, DHCP Snooping và cô lập cổng thừa vào VLAN 999 (Shutdown).
  3. Mọi kết quả kiểm thử runtime lab phải để nhãn `NOT RUN / PENDING LAB EXECUTION` nếu chưa kết nối trực tiếp thiết bị thực.
