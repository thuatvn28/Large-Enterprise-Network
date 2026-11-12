# Phase 3 Design Gate — Routing & WAN
# Cổng Thiết Kế Pha 3 — Định Tuyến & WAN

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — OSPF, eBGP (ISP), GRE/IPsec, Inter-site Overlay BGP  
**Branch:** `feature/phase0-phase1-network-design`  
**Date:** 2026-11-12  
**Status:** ✅ Design Approved — Pending Lab Execution

---

## 1. Phase 2 Prerequisite Audit / Kiểm Tra Điều Kiện Tiên Quyết Pha 2

> [!IMPORTANT]
> All Phase 2 items must PASS before Phase 3 implementation begins.

| # | Audit Item / Hạng Mục Kiểm Tra | Result / Kết Quả | Notes / Ghi Chú |
|---|-------------------------------|------------------|-----------------|
| 1 | VLAN / STP / HSRP alignment across all sites | ✅ PASS | VLAN IDs, STP priorities, HSRP groups consistent per design |
| 2 | 10 device config files present in `configs/` | ✅ PASS | All `.cfg` files committed on design branch |
| 3 | `validate_phase2_configs.py` exits with RC=0 | ✅ PASS | Static syntax and IP address validation passed |

---

## 2. OSPF Router-ID and Loopback0 Mapping / Ánh Xạ Router-ID OSPF và Loopback0

All 11 OSPF-participating devices:

| # | Device / Thiết Bị | Site | OSPF Area | Loopback0 IP | Router-ID |
|---|------------------|------|-----------|--------------|-----------|
| 1 | HCMC-EDGE | HCMC | Area 0 | 10.254.10.1/32 | 10.254.10.1 |
| 2 | HCMC-CORE-SW01 | HCMC | Area 0 | 10.254.10.2/32 | 10.254.10.2 |
| 3 | HCMC-CORE-SW02 | HCMC | Area 0 | 10.254.10.3/32 | 10.254.10.3 |
| 4 | HCMC-DC-SPINE01 | HCMC | Area 0 | 10.254.10.4/32 | 10.254.10.4 |
| 5 | HCMC-DC-LEAF01 | HCMC | Area 0 | 10.254.10.5/32 | 10.254.10.5 |
| 6 | HANOI-EDGE | Hanoi | Area 0 | 10.254.20.1/32 | 10.254.20.1 |
| 7 | HANOI-CORE-SW01 | Hanoi | Area 0 | 10.254.20.2/32 | 10.254.20.2 |
| 8 | HANOI-CORE-SW02 | Hanoi | Area 0 | 10.254.20.3/32 | 10.254.20.3 |
| 9 | DANANG-EDGE | Da Nang | Area 0 | 10.254.30.1/32 | 10.254.30.1 |
| 10 | DANANG-CORE-SW01 | Da Nang | Area 0 | 10.254.30.2/32 | 10.254.30.2 |
| 11 | DANANG-CORE-SW02 | Da Nang | Area 0 | 10.254.30.3/32 | 10.254.30.3 |

> [!NOTE]
> OSPF is single-area (Area 0) per site. Each site runs a separate OSPF process for intra-site reachability. The EDGE router redistributes the default route received from BGP into OSPF.

---

## 3. OSPF Adjacency Matrix / Ma Trận Liền Kề OSPF

All 9 intra-site OSPF links:

| # | Device-A | Interface-A | IP-A | Device-B | Interface-B | IP-B | Area | Network / Mạng |
|---|----------|-------------|------|----------|-------------|------|------|----------------|
| 1 | HCMC-CORE-SW01 | Gi0/0 | 10.255.10.1 | HCMC-EDGE | Gi0/0 | 10.255.10.2 | Area 0 | 10.255.10.0/30 |
| 2 | HCMC-CORE-SW02 | Gi0/0 | 10.255.10.5 | HCMC-EDGE | Gi0/3 | 10.255.10.6 | Area 0 | 10.255.10.4/30 |
| 3 | HCMC-CORE-SW01 | Gi1/0 | 10.255.11.1 | HCMC-DC-SPINE01 | Gi0/1 | 10.255.11.2 | Area 0 | 10.255.11.0/30 |
| 4 | HCMC-CORE-SW02 | Gi1/0 | 10.255.11.5 | HCMC-DC-SPINE01 | Gi0/2 | 10.255.11.6 | Area 0 | 10.255.11.4/30 |
| 5 | HCMC-DC-SPINE01 | Gi0/0 | 10.255.12.1 | HCMC-DC-LEAF01 | Gi0/0 | 10.255.12.2 | Area 0 | 10.255.12.0/30 |
| 6 | HANOI-CORE-SW01 | Gi0/0 | 10.255.20.1 | HANOI-EDGE | Gi0/0 | 10.255.20.2 | Area 0 | 10.255.20.0/30 |
| 7 | HANOI-CORE-SW02 | Gi0/0 | 10.255.20.5 | HANOI-EDGE | Gi0/3 | 10.255.20.6 | Area 0 | 10.255.20.4/30 |
| 8 | DANANG-CORE-SW01 | Gi0/0 | 10.255.30.1 | DANANG-EDGE | Gi0/0 | 10.255.30.2 | Area 0 | 10.255.30.0/30 |
| 9 | DANANG-CORE-SW02 | Gi0/0 | 10.255.30.5 | DANANG-EDGE | Gi0/3 | 10.255.30.6 | Area 0 | 10.255.30.4/30 |

---

## 4. WAN eBGP Peer Matrix / Ma Trận eBGP WAN

All 6 ISP peering sessions (3 sites × 2 ISPs):

| # | Local Device | Local-AS | Local-IP | Peer Device | Peer-AS | Peer-IP | Link |
|---|-------------|----------|----------|-------------|---------|---------|------|
| 1 | HCMC-EDGE | 65010 | 10.255.1.1 | ISP-A | 65101 | 10.255.1.2 | Gi0/1 ↔ Gi0/1 |
| 2 | HCMC-EDGE | 65010 | 10.255.1.5 | ISP-B | 65102 | 10.255.1.6 | Gi0/2 ↔ Gi0/1 |
| 3 | HANOI-EDGE | 65020 | 10.255.2.1 | ISP-A | 65101 | 10.255.2.2 | Gi0/1 ↔ Gi0/2 |
| 4 | HANOI-EDGE | 65020 | 10.255.2.5 | ISP-B | 65102 | 10.255.2.6 | Gi0/2 ↔ Gi0/2 |
| 5 | DANANG-EDGE | 65030 | 10.255.3.1 | ISP-A | 65101 | 10.255.3.2 | Gi0/1 ↔ Gi0/3 |
| 6 | DANANG-EDGE | 65030 | 10.255.3.5 | ISP-B | 65102 | 10.255.3.6 | Gi0/2 ↔ Gi0/3 |

---

## 5. GRE/IPsec Tunnel Matrix / Ma Trận Đường Hầm GRE/IPsec

All 3 inter-site tunnels:

| # | Tunnel | Source Device | Source Loopback | Dest Loopback | Tunnel IP (Local) | Tunnel IP (Peer) | Peer-AS | Encryption |
|---|--------|--------------|-----------------|---------------|-------------------|------------------|---------|------------|
| 1 | HCMC ↔ Hanoi | HCMC-EDGE | 10.254.10.1 | 10.254.20.1 | 10.253.12.1 | 10.253.12.2 | 65020 | AES-256 / IKEv2 |
| 2 | HCMC ↔ Da Nang | HCMC-EDGE | 10.254.10.1 | 10.254.30.1 | 10.253.13.1 | 10.253.13.2 | 65030 | AES-256 / IKEv2 |
| 3 | Hanoi ↔ Da Nang | HANOI-EDGE | 10.254.20.1 | 10.254.30.1 | 10.253.23.1 | 10.253.23.2 | 65030 | AES-256 / IKEv2 |

> [!NOTE]
> GRE tunnels are protected by IPsec profiles. Tunnel source/destination are Loopback0 addresses, requiring OSPF reachability first. ISP default route must be injected into OSPF before tunnel formation is possible.

---

## 6. Inter-site Overlay BGP Matrix / Ma Trận BGP Phủ Liên Chi Nhánh

3 eBGP sessions over IPsec tunnels:

| # | Local Device | Local-AS | Tunnel IP (Local) | Remote Device | Remote-AS | Tunnel IP (Peer) | Address Family | Purpose |
|---|-------------|----------|-------------------|--------------|-----------|------------------|----------------|---------|
| 1 | HCMC-EDGE | 65010 | 10.253.12.1 | HANOI-EDGE | 65020 | 10.253.12.2 | IPv4 Unicast | Site aggregate exchange |
| 2 | HCMC-EDGE | 65010 | 10.253.13.1 | DANANG-EDGE | 65030 | 10.253.13.2 | IPv4 Unicast | Site aggregate exchange |
| 3 | HANOI-EDGE | 65020 | 10.253.23.1 | DANANG-EDGE | 65030 | 10.253.23.2 | IPv4 Unicast | Site aggregate exchange |

> [!NOTE]
> EBGP multihop is NOT required since tunnel endpoints are direct adjacencies. `update-source Loopback0` or tunnel interface as source is used depending on IOS version.

---

## 7. Image Capability Notes / Ghi Chú Khả Năng Image

| Feature / Tính Năng | IOL / vIOS Support | Notes / Ghi Chú |
|--------------------|-------------------|-----------------|
| OSPF (OSPFv2) | ✅ Fully supported | Standard IOS feature |
| eBGP IPv4 Unicast | ✅ Fully supported | Standard IOS feature |
| IKEv2 | ✅ Supported on IOL/vIOS | Requires `crypto ikev2` config block |
| IPsec profile (tunnel protection) | ✅ Supported on IOL/vIOS | `tunnel protection ipsec profile` |
| GRE over IPsec | ✅ Supported on IOL/vIOS | Tunnel mode GRE, protected by IPsec |
| EVPN-VXLAN | ❌ NOT simulated in this phase | Requires dedicated platform (Nexus/EOS); out of scope |
| BGP Flowspec | ❌ Not in scope for Phase 3 | Placeholder for future phases |
| MPLS/LDP | ❌ Not in scope for Phase 3 | ISP connectivity is public Internet model |

---

## 8. Approved Prefixes for Inter-site Advertisement / Tiền Tố Được Phê Duyệt Quảng Bá Liên Chi Nhánh

| Site / Chi Nhánh | Approved Aggregate / Tiền Tố Hợp Lệ | Permitted / Cho Phép |
|-----------------|-------------------------------------|----------------------|
| HCMC | 10.10.0.0/16 | ✅ YES — advertised to all peers |
| Hanoi | 10.20.0.0/16 | ✅ YES — advertised to all peers |
| Da Nang | 10.30.0.0/16 | ✅ YES — advertised to all peers |

**Explicitly NOT advertised / Tuyệt Đối KHÔNG Quảng Bá:**

| Subnet Type / Loại Mạng | Prefix Pattern | Reason / Lý Do |
|------------------------|----------------|-----------------|
| Guest Network | 10.x.42.0/23 | Security isolation — guest traffic must not traverse WAN |
| IoT Network | 10.x.44.0/22 | Security isolation — IoT devices not permitted inter-site |
| Management Network | 10.x.1.0/24 | Mgmt plane isolation — not advertised to ISP or inter-site |

> [!CAUTION]
> Any configuration that uses `redistribute connected` or `redistribute ospf` into BGP is **strictly forbidden**. Only explicit `network` statements with the /16 aggregate are permitted. This prevents accidental advertisement of Guest, IoT, and Management subnets.
