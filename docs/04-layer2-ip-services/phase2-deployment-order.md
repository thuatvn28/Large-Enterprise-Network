# Quy Trình Triển Khai và Kế Hoạch Khôi Phục (Deployment Order & Rollback Plan)

Tài liệu này hướng dẫn thứ tự các bước nạp cấu hình Layer 2 và Dịch vụ IP vào các switch trong môi trường lab nhằm giảm thiểu rủi ro vòng lặp mạng (bridging loops) và mất kết nối quản trị.

---

## 1. Thứ Tự Triển Khai Chuẩn Hóa (Safe Deployment Order)

Để không gây gián đoạn đường truyền hoặc nghẽn mạng trong quá trình cấu hình, kỹ sư lab phải tuân thủ nghiêm ngặt quy trình 9 bước:

```text
[Bước 1: Backup] -> [Bước 2: Quản trị & Hostname] -> [Bước 3: VLAN DB & Blackhole]
       |
[Bước 4: Spanning Tree Mode & Priorities] -> [Bước 5: LACP EtherChannel Core-to-Core]
       |
[Bước 6: 802.1Q Trunks & Access Ports] -> [Bước 7: SVI & IPv4/IPv6 Dual-Stack]
       |
[Bước 8: HSRPv2 Redundancy] -> [Bước 9: DHCP Server Scopes & Branch Relays]
```

### Chi tiết từng bước:
1. **Bước 1 - Sao lưu cấu hình hiện tại:**
   - Trên mỗi node, chạy `copy running-config startup-config` và lưu một bản backup trước khi nạp (`copy running-config flash:backup_pre_phase2.cfg`).
2. **Bước 2 - Thiết lập Baseline Quản Trị:**
   - Đặt hostname, tạo tài khoản quản trị nội bộ an toàn, kích hoạt `ip ssh version 2` trên line vty 0 4.
3. **Bước 3 - Khai báo Cơ sở dữ liệu VLAN:**
   - Tạo toàn bộ VLAN IDs và gán đúng tên chuẩn (`EXEC_FINANCE`, `RND_ENGINEERING`, `LOGISTICS_OPS`, `CORP_USERS`, `VOICE`, `GUEST`, `IOT`, `SERVER_DC`, `MANAGEMENT`, `BLACKHOLE`).
4. **Bước 4 - Cấu hình Spanning Tree:**
   - Bắt buộc kích hoạt `spanning-tree mode rapid-pvst` TRƯỚC KHI bật các đường link trunk hoặc Etherchannel để loại trừ nguy cơ loop tạm thời.
   - Thiết lập `spanning-tree vlan ... root primary` và `root secondary` trên các Core Switch.
5. **Bước 5 - Cấu hình LACP Port-Channel 1:**
   - Tạo interface Port-Channel 1, gán mode trunk dot1q, đưa các cổng vật lý Gi0/1, Gi0/2 vào `channel-group 1 mode active`.
6. **Bước 6 - Cấu hình Trunks và Access Ports:**
   - Khai báo các đường trunk uplink với danh sách `switchport trunk allowed vlan ...` cụ thể.
   - Cấu hình access ports kèm `spanning-tree portfast` và `spanning-tree bpduguard enable`.
   - Đưa toàn bộ các cổng không dùng vào VLAN 999 và thực hiện `shutdown`.
7. **Bước 7 - Cấu hình SVIs (Layer 3 Interfaces):**
   - Bật tính năng định tuyến: `ip routing` và `ipv6 unicast-routing`.
   - Khai báo IP vật lý `.2` (Core 1) và `.3` (Core 2) trên các Interface VLAN.
8. **Bước 8 - Cấu hình HSRPv2:**
   - Cấu hình `standby version 2`, khai báo Virtual IP `.1` cho IPv4 và `::1` cho IPv6.
   - Cấu hình `standby <id> priority 110` kèm `standby <id> preempt` trên Core Switch chính.
9. **Bước 9 - Cấu hình DHCP Services:**
   - Nạp DHCP Pools trên service VM tập trung tại HQ sau khi bổ sung appliance phù hợp. Node GNS3 hiện mang nhãn `HQ-SERVICES-SRV01` là VPCS placeholder; không nạp DHCP server config lên node này.
   - Khai báo `ip helper-address 10.10.32.10` trên toàn bộ các SVI client tại Hanoi và Da Nang.

---

## 2. Kế Hoạch Khôi Phục Sự Cố (Rollback Plan)

Trong trường hợp xảy ra sự cố (loop STP, đứt kết nối quản trị, xung đột IP):

1. **Khôi phục nhanh cổng Trunk/EtherChannel:**
   - Nếu Port-Channel không hội tụ được, tách tạm thời các cổng thành phần:
     ```text
     default interface range Gi0/1 - 2
     interface range Gi0/1 - 2
      shutdown
     ```
2. **Khôi phục Default Gateway (Tránh xung đột HSRP):**
   - Nếu hai Core Switch cùng tranh chấp trạng thái Active (Split-brain):
     ```text
     interface range Vlan 10, Vlan 20, Vlan 30, Vlan 40, Vlan 50, Vlan 60, Vlan 70, Vlan 80, Vlan 99
      standby <id> priority 90
     ```
3. **Rollback toàn bộ thiết bị về trạng thái sạch:**
   - Nạp lại bản cấu hình backup đã lưu ở Bước 1:
     ```text
     copy flash:backup_pre_phase2.cfg startup-config
     reload
     ```
