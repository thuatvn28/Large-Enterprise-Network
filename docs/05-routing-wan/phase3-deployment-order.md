# Phase 3 Deployment Order & Step-by-Step Procedure
# Thứ Tự Triển Khai & Quy Trình Từng Bước Pha 3

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — Routing, WAN & Overlay Infrastructure  
**Target Devices:** HCMC/Hanoi/DaNang Edge Routers, Core Switches, DC Spine/Leaf, ISP Routers  
**Status:** Approved for Lab Execution

---

## 1. Overview & Dependencies / Tổng Quan & Điều Kiện Tiên Quyết

> [!IMPORTANT]
> **Prerequisites:**
> 1. Phase 2 L2 switching, VLANs, Trunks, LACP, STP, and HSRP must be fully deployed and operational.
> 2. Routed interconnect links between Core Switches and Edge Routers must be cabled according to the device inventory.
> 3. ISP transit links must be established in the emulation environment before testing WAN BGP.
> 4. Before enabling SSH, create a local privilege-15 admin account and enable secret from the device console (using the team's locally stored credentials); the repository intentionally stores no credentials.
> 5. Before applying the IPsec sections, replace `<PSK_REPLACE_WITH_ENV_VAR>` on every tunnel endpoint with the same secret from a secure local source. Do not commit the rendered value.

Example entered from console after replacing the placeholders locally:

```text
username <TVI_NET_USER> privilege 15 secret <device-specific-password>
enable secret <device-specific-enable-secret>
```

---

## 2. Deployment Sequence / Trình Tự Triển Khai (9 Bước)

```mermaid
flowchart TD
    S1["Bước 1: Pre-Checks & Backup"] --> S2["Bước 2: Cấu Hình Loopback0"]
    S2 --> S3["Bước 3: OSPFv2/v3 Nội Vùng (Area 0)"]
    S3 --> S4["Bước 4: Xác Minh OSPF Láng Giềng & Định Tuyến"]
    S4 --> S5["Bước 5: eBGP Ra ISP-A & ISP-B"]
    S5 --> S6["Bước 6: Xác Minh BGP ISP & Tuyến Mặc Định"]
    S6 --> S7["Bước 7: GRE over IPsec Tunnels"]
    S7 --> S8["Bước 8: Overlay eBGP Giữa Các Chi Nhánh"]
    S8 --> S9["Bước 9: End-to-End Validation & Routing Filter Audit"]
```

---

### Step 1: Pre-Checks & Baseline Backup
- **Thiết bị:** Tất cả thiết bị Core Switches & Edge Routers.
- **Hành động:** Lưu cấu hình Phase 2 hiện tại (`copy running-config startup-config`, lưu snapshot trên EVE-NG/GNS3).
- **Lệnh kiểm tra:** `show ip interface brief`, `show standby brief`, `show vlan brief`.
- **Tiêu chuẩn thành công:** Tất cả SVIs và cổng trunk ở trạng thái `up/up`, HSRP state chuẩn.

---

### Step 2: Loopback0 & Router-ID Configuration
- **Thiết bị:** 
  - HCMC: `HCMC-EDGE-RTR01` (10.254.10.1), `HCMC-CORE-SW01` (10.254.10.2), `HCMC-CORE-SW02` (10.254.10.3), `HCMC-DC-SPINE01` (10.254.10.4), `HCMC-DC-LEAF01` (10.254.10.5)
  - Hà Nội: `HANOI-EDGE-RTR01` (10.254.20.1), `HANOI-CORE-SW01` (10.254.20.2), `HANOI-CORE-SW02` (10.254.20.3)
  - Đà Nẵng: `DANANG-EDGE-RTR01` (10.254.30.1), `DANANG-CORE-SW01` (10.254.30.2), `DANANG-CORE-SW02` (10.254.30.3)
- **Hành động:** Tạo interface Loopback0, gán IP /32 và IPv6 /128.
- **Rollback:** `no interface Loopback0`.

---

### Step 3: Intra-Site OSPFv2 & OSPFv3 Deployment
- **Thiết bị:** Áp dụng các file add-on cho Core Switches và DC Spine/Leaf, cùng với Section 2 & 3 của Edge Routers.
  - `HCMC-CORE-SW01-phase3-addon.cfg`, `HCMC-CORE-SW02-phase3-addon.cfg`
  - `HCMC-DC-SPINE01.cfg`, `HCMC-DC-LEAF01.cfg`
  - `HANOI-CORE-SW01-phase3-addon.cfg`, `HANOI-CORE-SW02-phase3-addon.cfg`
  - `DANANG-CORE-SW01-phase3-addon.cfg`, `DANANG-CORE-SW02-phase3-addon.cfg`
- **Hành động:** 
  - Bật định tuyến L3 (`ip routing`, `ipv6 unicast-routing`).
  - Gán IP /30 trên các link transit (`no switchport`).
  - Bật `router ospf 1` và `ipv6 router ospf 1`; quảng bá SVI ở chế độ passive, chỉ gỡ passive trên các cổng transit P2P.
  - Kiểm tra edge học các subnet SVI và core học default route trước khi kiểm tra liên site.
- **Rollback:** `no router ospf 1`, `no ipv6 router ospf 1`.

---

### Step 4: OSPF Adjacency & Intra-Site Route Verification
- **Lệnh xác minh:**
  ```text
  show ip ospf neighbor
  show ip route ospf
  show ipv6 ospf neighbor
  ```
- **Tiêu chuẩn thành công:**
  - Tất cả quan hệ láng giềng OSPF transit ở trạng thái `FULL/ -` (Point-to-Point).
  - Loopback0 của các thiết bị cùng site học được qua OSPF O/O IA.

---

### Step 5: ISP-Facing eBGP Deployment
- **Thiết bị:** `ISP-A-RTR01`, `ISP-B-RTR01`, và Section 8 trên 3 Edge Routers.
- **Hành động:**
  - Nạp cấu hình ISP-A (AS 65101) và ISP-B (AS 65102).
  - Nạp Prefix-Lists (`PL-HCMC-OUT`, `PL-DEFAULT-ONLY`), Route-Maps (`RM-ISP-A-IN`, `RM-ISP-B-IN`, `RM-ISP-OUT`).
  - Kích hoạt BGP neighbor trên các liên kết WAN vật lý (Gi0/1, Gi0/2).
- **Rollback:** `no router bgp <ASN>` trên Edge Router hoặc `neighbor <IP> shutdown`.

---

### Step 6: WAN eBGP Verification & Primary/Backup Failover Check
- **Lệnh xác minh:**
  ```text
  show ip bgp summary
  show ip route bgp
  ```
- **Tiêu chuẩn thành công:**
  - BGP session với ISP-A và ISP-B ở trạng thái `Established`.
  - Tuyến `0.0.0.0/0` qua ISP-A có `Local-Preference 150` được chọn làm Best Path.
  - Tuyến qua ISP-B có `Local-Preference 100` ở trạng thái dự phòng.

---

### Step 7: GRE over IPsec Full-Mesh Tunnel Deployment
- **Thiết bị:** 3 Edge Routers (`HCMC-EDGE-RTR01`, `HANOI-EDGE-RTR01`, `DANANG-EDGE-RTR01`).
- **Hành động:**
  - Cấu hình IKEv2 Proposal, Policy, Keyring (PSK placeholder), Profile.
  - Cấu hình IPsec Transform-Set & IPsec Profile `TVI-IPSEC-PROF`.
  - Tạo Tunnel interfaces (Tunnel12, Tunnel13, Tunnel23) với `tunnel protection ipsec profile TVI-IPSEC-PROF`.
- **Lệnh xác minh:**
  ```text
  show crypto ikev2 sa
  show crypto ipsec sa
  ping 10.253.12.2 source Tunnel12
  ```
- **Rollback:** `no interface Tunnel<X>`, `no crypto ipsec profile TVI-IPSEC-PROF`.

---

### Step 8: Inter-Site Overlay eBGP Deployment
- **Thiết bị:** 3 Edge Routers.
- **Hành động:**
  - Cấu hình eBGP peering qua IP của Tunnel interfaces:
    - HCMC (AS 65010) ↔ Hanoi (AS 65020) qua Tunnel12 (`10.253.12.0/30`)
    - HCMC (AS 65010) ↔ DaNang (AS 65030) qua Tunnel13 (`10.253.13.0/30`)
    - Hanoi (AS 65020) ↔ DaNang (AS 65030) qua Tunnel23 (`10.253.23.0/30`)
  - Bật `ebgp-multihop 2`, `update-source TunnelX`.
  - Quảng bá dải mạng aggregate site (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`).
- **Rollback:** `no neighbor 10.253.X.X` trong `router bgp`.

---

### Step 9: End-to-End Validation & Security Route Leak Audit
- **Hành động:**
  - Chạy toàn bộ 15 kịch bản kiểm thử trong `phase3-validation-plan.md`.
  - Kiểm tra bảng định tuyến BGP để đảm bảo không có route rò rỉ:
    - Guest (VLAN 60), IoT (VLAN 70), và Management (VLAN 99) **không** được quảng bá sang chi nhánh khác hoặc ra ngoài ISP.
  - Kiểm tra tính liên lạc giữa các site qua đường hầm IPsec được mã hoá.
  - Thực hiện lưu cấu hình: `write memory` trên tất cả thiết bị.
