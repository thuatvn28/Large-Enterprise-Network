# Tài Liệu Thiết Kế Kiến Trúc Mạng TVI (Network Architecture Design)

## 1. Tổng Quan Kiến Trúc Doanh Nghiệp (Target Architecture)

Hệ thống mạng TechViet Innovations (TVI) được thiết kế theo mô hình phân tầng module hóa (Enterprise Modular Architecture), kết nối 3 địa điểm thông qua mạng diện rộng đa nhà mạng (Dual ISP SD-WAN / Overlay):
- **Trụ sở chính TP. Hồ Chí Minh (HCMC HQ):** Trung tâm điều hành, đặt Data Center tập trung (Spine-Leaf Fabric), Core/Distribution LAN, dịch vụ quản trị tập trung (DHCP, DNS, NTP, Syslog, Automation Host).
- **Phân viện R&D Hà Nội (Hanoi Branch):** Trung tâm nghiên cứu AI, HPC clusters, campus LAN hiệu năng cao, edge kết nối dual ISP.
- **Trung tâm Logistics Đà Nẵng (Da Nang Branch):** Kho vận thông minh, trung tâm điều hành IoT (>10.000 thiết bị), hệ thống camera & cảm biến, edge kết nối dual ISP.

```text
                      +---------------------------------------+
                      |               WAN CLOUD               |
                      |   [ISP-A: AS 65101] [ISP-B: AS 65102] |
                      +----+-------------+--------------+-----+
                           |             |              |
                +----------+             |              +----------+
                |                        |                         |
       +--------+--------+      +--------+--------+       +--------+--------+
       |   HCMC HQ EDGE  |      | HANOI R&D EDGE  |       | DANANG LOG EDGE |
       |  (AS 65010)     |      |  (AS 65020)     |       |  (AS 65030)     |
       +--------+--------+      +--------+--------+       +--------+--------+
                |                        |                         |
         [Dual Core/Dist]         [Dual Core/Dist]          [Dual Core/Dist]
                |                        |                         |
         [DC Spine-Leaf]          [R&D Compute]             [Warehouse IoT]
```

---

## 2. Phân Tách: Target Architecture vs. Lab Simulation Scope

Theo quy định nghiêm ngặt tại **Mục 1.2 và Mục 5.3 của Implementation Brief**, thiết kế được phân định rõ ràng giữa mục tiêu toàn diện và phạm vi mô phỏng khả thi trên môi trường ảo hóa:

| Thành phần | Kiến trúc Mục tiêu (Target Architecture) | Phạm vi Mô phỏng Lab (Simulation Scope) | Lý do & Giải pháp thay thế |
|---|---|---|---|
| **Data Center Fabric** | Spine-and-Leaf chạy MP-BGP EVPN control plane và VXLAN data encapsulation | Spine-and-Leaf chạy L3 Routed Underlay + MP-BGP Overlay | Image Cisco vIOS/IOL không hỗ trợ phần cứng VXLAN data plane (cần Nexus 9000v 8GB RAM/node). Lab vẫn chứng minh trọn vẹn luồng BGP Spine-Leaf. |
| **WAN & Overlay** | Cisco SD-WAN (vSmart/vEdge) hoặc DMVPN/IPsec Hub-and-Spoke với dual underlay | GRE over IPsec với eBGP Inter-site peering qua IPsec Tunnel | Mô phỏng chính xác hành vi mã hóa end-to-end, dynamic routing overlay và failover WAN giữa 2 ISP. |
| **Wireless LAN** | Cisco 9800 WLC tập trung tại HQ, kết nối CAPWAP đến Lightweight APs tại các chi nhánh | Phân tách VLAN 60 (Guest) và VLAN 40 (Corp) trên Switchport access | vWLC yêu cầu license và tài nguyên lớn; mô phỏng logic phân tách mạng không dây qua L2/L3 segmentation. |
| **Zero Trust / SASE** | SASE Cloud Edge kết nối ZTNA Client/Connector | Zone-based Access Control Lists (ACLs) & Micro-segmentation | Đảm bảo đúng nguyên tắc least-privilege: Guest/IoT bị chặn hoàn toàn tới Corporate & Management. |
| **High Availability** | 99.99% SLA doanh nghiệp (Multi-chassis LACP, Redundant Power/Links) | Redundant HSRP v2, Dual Core links LACP, Dual Uplink eBGP failover | Chứng minh bằng cơ chế chuyển đổi dự phòng (failover tests) trong lab thực tế. |

---

## 3. Kiến Trúc Định Tuyến (Routing Architecture)

### 3.1. Underlay Routing (Nội bộ Site - IGP)
- **Giao thức:** **OSPFv2** (cho IPv4) và **OSPFv3** (cho IPv6) chạy trong Single Area (Area 0) tại từng site.
- **Router ID:** Sử dụng địa chỉ Loopback0 ổn định của từng thiết bị (`10.254.x.x`).
- **Passive Interface:** Kích hoạt `passive-interface default`, chỉ mở OSPF trên các link point-to-point nối giữa các L3 switch và router. Các SVI VLAN người dùng tuyệt đối không gửi OSPF Hello để tránh rò rỉ topology và nguy cơ tấn công L3.

### 3.2. External Peering (ISP Underlay - eBGP)
- Mỗi WAN Edge router thiết lập phiên **eBGP** với ISP-A (AS 65101) và ISP-B (AS 65102).
- Nhận default route (`0.0.0.0/0` và `::/0`) từ ISP để phục vụ Local Internet Breakout tại từng site.
- Quảng bá public/external IP của từng site ra ISP.

### 3.3. Inter-Site Overlay Routing (MP-eBGP over IPsec)
- Giữa các site thiết lập các đường hầm **GRE over IPsec** bảo mật qua mạng ISP.
- **BGP Overlay:** Chạy eBGP giữa các Private Autonomous Systems:
  - HCMC HQ: `AS 65010`
  - Hanoi R&D: `AS 65020`
  - Da Nang Logistics: `AS 65030`
- Các site chỉ quảng bá các dải mạng nội bộ hợp lệ của mình (HQ: `10.10.0.0/16`, Hanoi: `10.20.0.0/16`, Da Nang: `10.30.0.0/16`) qua tunnel. Dải Management (`VLAN 99`) và Guest (`VLAN 60`) được chặn không quảng bá ra WAN.

---

## 4. Kiến Trúc Chuyển Mạch & Dự Phòng Lớp 2 (Layer 2 & HA)

- **Spanning Tree Protocol:** Triển khai **Rapid-PVST+** (hoặc MSTP), cấu hình độ ưu tiên STP rõ ràng:
  - `HCMC-CORE-SW01`: Root Primary cho VLAN chẵn (10, 40, 60, 80), Root Secondary cho VLAN lẻ.
  - `HCMC-CORE-SW02`: Root Primary cho VLAN lẻ (20, 30, 50, 70, 99), Root Secondary cho VLAN chẵn.
- **EtherChannel:** LACP (802.3ad) active-active giữa các cặp switch tương thích (tối thiểu 2 physical links gom thành 1 Port-Channel).
- **Default Gateway Redundancy:** Sử dụng **HSRPv2** trên các SVI:
  - Virtual IP luôn là địa chỉ `.1` của subnet.
  - Thiết bị chính mang IP `.2`, Priority 110 (kèm preemption).
  - Thiết bị phụ mang IP `.3`, Priority 100.
- **Bảo mật cổng (L2 Security):**
  - Kích hoạt `spanning-tree portfast` và `spanning-tree bpduguard enable` trên mọi cổng Access.
  - Các cổng không sử dụng được đưa vào `VLAN 999 (BLACKHOLE)` và thực hiện `shutdown`.

---

## 5. Chính Sách Vùng Bảo Mật & Luồng Dữ Liệu (Security Zones)

Hệ thống phân chia 7 vùng bảo mật kiểm soát bằng Access Control Lists (ACLs):

```text
+--------------------------------------------------------------------------+
|                            MA TRẬN KIỂM SOÁT LUỒNG DỮ LIỆU                |
+-------------------+-----------+---------+-----+--------+------+----------+
| Nguồn \ Đích      | Corporate | Guest   | IoT | Server | Mgmt | Internet |
+-------------------+-----------+---------+-----+--------+------+----------+
| Corporate (40/10) | PERMIT    | DENY    | PERMIT (App) | PERMIT | DENY*| PERMIT   |
| Guest (60)        | DENY      | ISOLATE | DENY| DENY   | DENY | PERMIT   |
| IoT (70)          | DENY      | DENY    | DENY| PERMIT (Data)| DENY | DENY**   |
| Server/DC (80)    | PERMIT (Resp) | DENY| PERMIT (Resp)| PERMIT | DENY | PERMIT   |
| Management (99)   | PERMIT    | PERMIT  | PERMIT | PERMIT | PERMIT | DENY    |
+-------------------+-----------+---------+-----+--------+------+----------+
* Truy cập quản trị chỉ cho phép từ trạm Automation Host hoặc IP chuyên trách.
** Thiết bị IoT chỉ được gửi telemetry về Server DC nội bộ, không tự do ra Internet trừ khi được cấp phép.
```
