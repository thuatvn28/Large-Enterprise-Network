# Phase 4 NAT/PAT & Dual-ISP Internet Design
# Thiết Kế Dịch Địa Chỉ Mạng (NAT/PAT) & Đa Kết Nối Internet Pha 4

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Internet Edge & NAT Infrastructure  
**Target Routing:** Phase 3 BGP Dual-ISP Multi-Homed (ISP-A Primary, ISP-B Backup)  
**Status:** Approved for Implementation

---

## 1. Tổng Quan Kiến Trúc NAT Doanh Nghiệp TVI

Hệ thống triển khai **Port Address Translation (PAT / NAT Overload)** trực tiếp tại các Router biên (WAN Edge Routers) của 3 chi nhánh (`HCMC-EDGE-RTR01`, `HANOI-EDGE-RTR01`, `DANANG-EDGE-RTR01`), cho phép người dùng tại chỗ truy cập Internet trực tiếp (Local Internet Breakout):
- **ISP-A (Primary):** Được chọn làm đường đi chính nhờ chính sách BGP `Local-Preference 150` đã triển khai ở Pha 3.
- **ISP-B (Backup):** Đóng vai trò đường dự phòng tự động với `Local-Preference 100`.

---

## 2. Phân Định Giao Diện Mạng & Luồng Dịch (Interface Role Matrix)

```text
       [ISP-A: 10.255.x.x] (ip nat outside)       [ISP-B: 10.255.x.x] (ip nat outside)
                   \                                     /
             Gi0/1  \                                   /  Gi0/2
                     +---------------------------------+
                     |         WAN EDGE ROUTER         |
                     +---------------------------------+
                             /                 \
                      Gi0/0 /                   \ Gi0/3
                           /                     \
       (ip nat inside)                            (ip nat inside)
   [To CORE-SW01: 10.255.x.x]                 [To CORE-SW02: 10.255.x.x]
```

| Router Biên | Cổng Bên Trong (`ip nat inside`) | Cổng Bên Ngoài (`ip nat outside`) |
|---|---|---|
| `HCMC-EDGE-RTR01` | `GigabitEthernet0/0`, `GigabitEthernet0/3` | `GigabitEthernet0/1` (ISP-A), `GigabitEthernet0/2` (ISP-B) |
| `HANOI-EDGE-RTR01` | `GigabitEthernet0/0`, `GigabitEthernet0/3` | `GigabitEthernet0/1` (ISP-A), `GigabitEthernet0/2` (ISP-B) |
| `DANANG-EDGE-RTR01` | `GigabitEthernet0/0`, `GigabitEthernet0/3` | `GigabitEthernet0/1` (ISP-A), `GigabitEthernet0/2` (ISP-B) |

---

## 3. Chính Sách Miễn Trừ NAT Cho Lưu Lượng VPN (VPN NAT Exemption)

> [!CRITICAL]
> **Yêu cầu bảo mật cốt lõi:**
> Lưu lượng giữa các chi nhánh (ví dụ: máy tính tại TP.HCM kết nối đến máy chủ tại Hà Nội hoặc Đà Nẵng) đi qua các đường hầm IPsec (`Tunnel12`, `Tunnel13`, `Tunnel23`) **TUYỆT ĐỐI KHÔNG ĐƯỢC BỊ BIẾN ĐỔI ĐỊA CHỈ (NAT)**. Nếu bị dịch sang IP của cổng ISP, các gói tin sẽ không thể tìm thấy tuyến đường trong overlay và gây gián đoạn toàn bộ mạng nội bộ.

Cơ chế miễn trừ được thực hiện thông qua **Access Control List định tuyến nguồn (Policy ACL)**:
- Dòng đầu tiên của ACL đặt lệnh `deny` đối với toàn bộ không gian mạng doanh nghiệp (`10.0.0.0/8` đến `10.0.0.0/8`).
- Các dòng tiếp theo đặt lệnh `permit` cho các dải mạng được phép truy cập Internet công cộng (Corporate Users, Guest, Server khi có nhu cầu). Dải IoT và Management **KHÔNG** được cấp phép ra Internet.

Ví dụ ACL chuẩn hóa trên `HCMC-EDGE-RTR01`:
```text
ip access-list extended ACL-NAT-PERMIT
 ! --- BƯỚC 1: Miễn trừ NAT cho toàn bộ traffic nội bộ liên chi nhánh (Overlay/Tunnel) ---
 deny   ip 10.10.0.0 0.0.255.255 10.0.0.0 0.255.255.255
 ! --- BƯỚC 2: Cấp phép NAT Internet cho Corporate Users (VLAN 40) ---
 permit ip 10.10.0.0 0.0.31.255 any
 ! --- BƯỚC 3: Cấp phép NAT Internet cho Ban Lãnh đạo & Tài chính (VLAN 10) ---
 permit ip 10.10.48.0 0.0.0.255 any
 ! --- BƯỚC 4: Cấp phép NAT Internet cho Khách (VLAN 60) ---
 permit ip 10.10.42.0 0.0.1.255 any
 ! --- BƯỚC 5: Chặn toàn bộ IoT (VLAN 70) và Quản trị (VLAN 99) ra Internet ---
 deny   ip any any
```

---

## 4. Cấu Hình Route-Map Cho Đa Nhà Mạng ISP (Dual-ISP PAT)

Để đảm bảo các gói tin đi ra cổng nào sẽ được dịch đúng theo địa chỉ IP của cổng đó, router sử dụng cơ chế **Route-Map-based NAT Overload**:

```text
! Route-map gắn với cổng ISP-A
route-map RM-NAT-ISP-A permit 10
 match ip address ACL-NAT-PERMIT
 match interface GigabitEthernet0/1
!
! Route-map gắn với cổng ISP-B
route-map RM-NAT-ISP-B permit 10
 match ip address ACL-NAT-PERMIT
 match interface GigabitEthernet0/2
!
! Áp dụng dịch địa chỉ Overload ra 2 ISP độc lập
ip nat inside source route-map RM-NAT-ISP-A interface GigabitEthernet0/1 overload
ip nat inside source route-map RM-NAT-ISP-B interface GigabitEthernet0/2 overload
```

### Cơ Chế Chuyển Mạch Tự Động (Automatic Failover):
1. **Ở điều kiện bình thường:** BGP chọn tuyến `0.0.0.0/0` qua ISP-A (Next-hop `10.255.x.2`, Local-Pref 150). Gói tin được định tuyến ra cổng `Gi0/1` -> Khớp với `RM-NAT-ISP-A` -> Dịch sang IP của cổng `Gi0/1`.
2. **Khi ISP-A gặp sự cố:** Phiên eBGP với ISP-A đứt, tuyến mặc định qua ISP-A bị rút khỏi bảng định tuyến. Tuyến `0.0.0.0/0` qua ISP-B (Local-Pref 100) lập tức trở thành Best Path. Gói tin được chuyển hướng ra `Gi0/2` -> Khớp với `RM-NAT-ISP-B` -> Tự động dịch sang IP của cổng `Gi0/2` mà không cần can thiệp thủ công.
