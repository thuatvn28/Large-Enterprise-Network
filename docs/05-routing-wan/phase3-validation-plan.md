# Phase 3 Validation Plan — Routing, WAN & Overlay
# Kế Hoạch Kiểm Thử Pha 3 — Định Tuyến, WAN & Overlay

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — Routing, WAN & Overlay Infrastructure  
**Author:** Network Architecture & Engineering Team  
**Scope:** 16 Test Cases (OSPF, WAN eBGP, IPsec Tunnels, IPv4/IPv6 Overlay BGP, Route Security)

---

## 1. Test Summary Matrix / Bảng Tổng Hợp Kiểm Thử

| Test ID | Test Category / Phân Loại | Target Devices / Thiết Bị | Objective / Mục Tiêu | Execution Mode |
|---|---|---|---|---|
| `T-OSPF-01` | OSPF Adjacency | All Core & Edge Routers | Xác minh tất cả 9 liên kết transit thiết lập quan hệ láng giềng FULL | Emulation Lab |
| `T-OSPF-02` | OSPF Route Learning | Core Switches | Kiểm tra học đầy đủ Loopback0 và route transit nội bộ site | Emulation Lab |
| `T-OSPF-03` | OSPF Passive Interface | Edge & Core | Đảm bảo tính năng passive-interface default chặn gửi OSPF Hello ra LAN | Emulation Lab |
| `T-OSPF-04` | OSPF IPv6 (OSPFv3) | Edge & Core | Xác minh OSPFv3 neighbor hình thành và trao đổi Link-Local / IPv6 prefixes | Emulation Lab |
| `T-BGP-01` | ISP eBGP Sessions | Edge Routers, ISP Routers | 6 phiên eBGP tới ISP-A (AS 65101) và ISP-B (AS 65102) đạt Established | Emulation Lab |
| `T-BGP-02` | Default Route Acceptance | Edge Routers | Nhận default route 0.0.0.0/0 từ cả 2 ISP; ưu tiên ISP-A với Local-Pref 150 | Emulation Lab |
| `T-BGP-03` | Outbound Aggregate Filtering | Edge Routers | Chỉ quảng bá prefix aggregate /16 của site ra ISP (PL-HCMC-OUT, v.v.) | Emulation Lab |
| `T-BGP-04` | ISP WAN Failover | Edge Routers | Shutdown liên kết ISP-A, kiểm tra lưu lượng tự động chuyển sang ISP-B | Emulation Lab |
| `T-TUNNEL-01` | IKEv2 Phase 1 SA | Edge Routers | Thiết lập IKEv2 Security Association giữa các cặp site (HCMC, HN, DN) | Emulation Lab |
| `T-TUNNEL-02` | IPsec Phase 2 SA | Edge Routers | IPsec SA chuyển sang active, có gói tin mã hoá (encaps/decaps > 0) | Emulation Lab |
| `T-TUNNEL-03` | Tunnel P2P Reachability | Edge Routers | Ping thành công giữa các đầu Tunnel qua dải `10.253.x.x/30` | Emulation Lab |
| `T-OVERLAY-01` | Overlay eBGP Peering | Edge Routers | Thiết lập phiên BGP qua Tunnel interfaces giữa 3 site | Emulation Lab |
| `T-OVERLAY-02` | Inter-Site Route Exchange | Edge Routers | Trao đổi thành công tuyến đường các site (10.10.0.0/16, 10.20.0.0/16, 10.30.0.0/16) | Emulation Lab |
| `T-OVERLAY-03` | IPv6 MP-BGP Route Exchange | Edge Routers, ISP Routers | Học đúng default IPv6 từ ISP và quảng bá duy nhất site aggregate `/48` qua ISP/tunnel | Emulation Lab |
| `T-FILTER-01` | Guest/IoT Route & ACL Isolation | Edge Routers, Core Switches | Chỉ quảng bá aggregate site; Guest/IoT không có prefix riêng và bị SVI ACL chặn truy cập nội bộ | Emulation Lab |
| `T-FILTER-02` | Management Route & VTY Protection | Edge Routers, Core Switches | Chỉ quảng bá aggregate site; VTY chỉ nhận SSH từ các subnet Management được phép | Emulation Lab |

---

## 2. Detailed Test Cases / Chi Tiết Từng Kịch Bản Kiểm Thử

### Kịch bản T-OSPF-01: OSPF Neighbor Adjacency
- **Mục tiêu:** Kiểm tra toàn bộ 9 liên kết transit P2P đều ở trạng thái FULL.
- **Lệnh thực thi:**
  ```text
  show ip ospf neighbor
  ```
- **Kết quả mong đợi:** 
  - `HCMC-EDGE-RTR01`: 2 neighbors (Gi0/0 tới SW01, Gi0/3 tới SW02) ở state `FULL/ -`.
  - `HCMC-CORE-SW01`: 2 neighbors (Gi0/0 tới EDGE, Gi1/0 tới SPINE01) ở state `FULL/ -`.
  - `HANOI-EDGE-RTR01`: 2 neighbors (Gi0/0 tới SW01, Gi0/3 tới SW02) ở state `FULL/ -`.
  - `DANANG-EDGE-RTR01`: 2 neighbors (Gi0/0 tới SW01, Gi0/3 tới SW02) ở state `FULL/ -`.

---

### Kịch bản T-OSPF-02: OSPF Routing Table Verification
- **Mục tiêu:** Bảng định tuyến OSPF chứa đầy đủ Loopback0 của các thiết bị trong cùng Site.
- **Lệnh thực thi:**
  ```text
  show ip route ospf
  ```
- **Kết quả mong đợi:**
  - Trên `HCMC-EDGE-RTR01` thấy các routes: `10.254.10.2/32`, `10.254.10.3/32`, `10.254.10.4/32`, `10.254.10.5/32`.

---

### Kịch bản T-OSPF-03: Passive-Interface Enforcement
- **Mục tiêu:** Đảm bảo Hello packets không phát ra các cổng hướng xuống switch access hoặc cổng không định tuyến.
- **Lệnh thực thi:**
  ```text
  show ip ospf interface
  ```
- **Kết quả mong đợi:**
  - Loopback0 hiển thị trạng thái `Loopback (passive)`.
  - Cổng transit vật lý hiển thị `Point-to-Point, Network Type POINT_TO_POINT`.

---

### Kịch bản T-OSPF-04: OSPFv3 Neighbor Adjacency (IPv6)
- **Mục tiêu:** OSPFv3 thiết lập qua địa chỉ Link-Local IPv6 trên các liên kết transit.
- **Lệnh thực thi:**
  ```text
  show ipv6 ospf neighbor
  show ipv6 route ospf
  ```
- **Kết quả mong đợi:** Neighbors đạt trạng thái `FULL/ -`, học được IPv6 Loopback0.

---

### Kịch bản T-BGP-01: ISP eBGP Sessions
- **Mục tiêu:** Xác minh 6 phiên BGP với 2 nhà mạng ISP-A và ISP-B.
- **Lệnh thực thi:**
  ```text
  show ip bgp summary
  ```
- **Kết quả mong đợi:**
  - Mỗi Edge Router có 2 sessions (ISP-A AS 65101, ISP-B AS 65102) với `State/PfxRcd` là một số nguyên (ít nhất 1 route).

---

### Kịch bản T-BGP-02: Default Route & Local Preference Validation
- **Mục tiêu:** Nhận `0.0.0.0/0` từ cả 2 ISP; chọn ISP-A nhờ Local-Preference 150.
- **Lệnh thực thi:**
  ```text
  show ip bgp 0.0.0.0
  show ip route 0.0.0.0
  ```
- **Kết quả mong đợi:**
  - Đường qua ISP-A có `LocPrf 150`, được đánh dấu `*>` (Best Path).
  - Đường qua ISP-B có `LocPrf 100`, được đánh dấu `*` (Backup Path).

---

### Kịch bản T-BGP-03: Outbound Aggregate Prefix Filtering
- **Mục tiêu:** Edge Router chỉ phát tán tuyến aggregate ra ngoài Internet.
- **Lệnh thực thi:**
  ```text
  show ip bgp neighbors 10.255.1.2 advertised-routes
  ```
- **Kết quả mong đợi:**
  - Trên HCMC-EDGE: Chỉ xuất hiện duy nhất prefix `10.10.0.0/16`. Không có các subnet chi tiết /24 hay /23.

### Kịch bản T-OVERLAY-03: IPv6 MP-BGP Prefix Filtering
- **Mục tiêu:** Xác minh IPv6 default được nhận từ ISP và mỗi site chỉ quảng bá aggregate `/48` của chính site qua ISP và tunnel.
- **Lệnh thực thi:**
  ```text
  show bgp ipv6 unicast summary
  show bgp ipv6 unicast neighbors 10.255.1.2 advertised-routes
  show ipv6 route bgp
  ```
- **Kết quả mong đợi:** ISP peers gửi `::/0`; overlay peers chỉ nhận prefix site được phép (`2001:db8:10::/48`, `2001:db8:20::/48`, `2001:db8:30::/48`), không nhận default từ site khác.

---

### Kịch bản T-BGP-04: WAN ISP Failover Test
- **Mục tiêu:** Kiểm tra chuyển mạch dự phòng khi đường chính gặp sự cố.
- **Hành động & Lệnh thực thi:**
  ```text
  interface GigabitEthernet0/1
   shutdown
  ! Sau đó kiểm tra:
  show ip route 0.0.0.0
  ```
- **Kết quả mong đợi:** Tuyến `0.0.0.0/0` chuyển sang next-hop của ISP-B trong vòng vài giây mà không làm gián đoạn toàn bộ mạng.

---

### Kịch bản T-TUNNEL-01: IKEv2 Phase 1 SA
- **Mục tiêu:** Xác nhận đàm phán thành công IKEv2 SA giữa các site.
- **Lệnh thực thi:**
  ```text
  show crypto ikev2 sa
  ```
- **Kết quả mong đợi:** Hiển thị 2 IKEv2 SAs (ví dụ trên HCMC kết nối tới HN và DN) ở trạng thái `READY` với thuật toán `AES-CBC-256 / SHA256 / DH14`.

---

### Kịch bản T-TUNNEL-02: IPsec Phase 2 SA Verification
- **Mục tiêu:** Xác nhận kênh mã hoá ESP hoạt động bình thường.
- **Lệnh thực thi:**
  ```text
  show crypto ipsec sa
  ```
- **Kết quả mong đợi:** `Status: ACTIVE`, số lượng gói tin `#pkts encaps` và `#pkts decaps` tăng dần khi có traffic.

---

### Kịch bản T-TUNNEL-03: GRE Tunnel P2P Reachability
- **Mục tiêu:** Kiểm tra tính kết nối trực tiếp trong đường hầm.
- **Lệnh thực thi:**
  ```text
  ping 10.253.12.2 source Tunnel12
  ping 10.253.13.2 source Tunnel13
  ```
- **Kết quả mong đợi:** Tỷ lệ thành công 100% (5/5 packets).

---

### Kịch bản T-OVERLAY-01: Inter-Site Overlay eBGP Peering
- **Mục tiêu:** Kiểm tra phiên BGP liên chi nhánh chạy qua IPsec tunnel.
- **Lệnh thực thi:**
  ```text
  show ip bgp summary | include 10.253.
  ```
- **Kết quả mong đợi:**
  - Session tới remote tunnel IPs ở trạng thái `Established` (Up).

---

### Kịch bản T-OVERLAY-02: Inter-Site Prefix Reachability
- **Mục tiêu:** Học được dải mạng các site bạn qua Overlay BGP.
- **Lệnh thực thi:**
  ```text
  show ip route bgp | include 10.
  ```
- **Kết quả mong đợi:**
  - HCMC học được `10.20.0.0/16` (Hà Nội) và `10.30.0.0/16` (Đà Nẵng) với next-hop là IP Tunnel tương ứng.

---

### Kịch bản T-FILTER-01: Guest & IoT Route Isolation
- **Mục tiêu:** Đảm bảo lưu lượng Khách và Thiết bị IoT không thể tiếp cận qua Overlay WAN.
- **Lệnh thực thi:**
  ```text
  show ip bgp 10.10.42.0/23
  show ip bgp 10.10.44.0/22
  ```
- **Kết quả mong đợi:** Không có thông tin route được phát tán qua tunnel BGP (`Network not in table` hoặc không được gửi sang peer).

---

### Kịch bản T-FILTER-02: Management Subnet Leak Protection
- **Mục tiêu:** Đảm bảo VLAN 99 (Quản trị) nội bộ không bao giờ bị phát tán ra Internet.
- **Lệnh thực thi:**
  ```text
  show ip bgp neighbors 10.255.1.2 advertised-routes | include 10.10.1.0
  ```
- **Kết quả mong đợi:** Trống (Không có prefix quản trị nào bị rò rỉ).
