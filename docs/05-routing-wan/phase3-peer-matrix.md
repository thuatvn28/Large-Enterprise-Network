# Phase 3 Peer Matrix — Full Reference Tables
# Ma Trận Ngang Hàng Pha 3 — Bảng Tham Chiếu Đầy Đủ

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — Routing & WAN Peer Reference  
**Branch:** `feature/phase0-phase1-network-design`  
**Date:** 2026-11-12

---

## 1. OSPF Adjacency Table / Bảng Liền Kề OSPF

All 9 intra-site OSPF point-to-point links:

| # | Device-A | Interface-A | IP-A | Device-B | Interface-B | IP-B | Area | Network |
|---|----------|-------------|------|----------|-------------|------|------|---------|
| 1 | HCMC-CORE-SW01 | Gi0/0 | 10.255.10.1 | HCMC-EDGE | Gi0/0 | 10.255.10.2 | Area 0 | 10.255.10.0/30 |
| 2 | HCMC-CORE-SW02 | Gi0/0 | 10.255.10.5 | HCMC-EDGE | Gi0/3 | 10.255.10.6 | Area 0 | 10.255.10.4/30 |
| 3 | HCMC-CORE-SW01 | Gi1/0 | 10.255.11.1 | HCMC-DC-SPINE01 | Gi0/1 | 10.255.11.2 | Area 0 | 10.255.11.0/30 |
| 4 | HCMC-CORE-SW02 | Gi1/0 | 10.255.11.5 | HCMC-DC-SPINE01 | Gi0/2 | 10.255.11.6 | Area 0 | 10.255.11.4/30 |
| 5 | HCMC-DC-SPINE01 | Gi0/0 | 10.255.12.1 | HCMC-DC-LEAF01 | Gi0/0 | 10.255.12.2 | Area 0 | 10.255.12.0/30 |
| 6 | HANOI-CORE-SW01 | Gi0/0 | 10.255.20.1 | HANOI-EDGE | Gi0/0 | 10.255.20.2 | Area 0 | 10.255.20.0/30 |
| 7 | HANOI-CORE-SW02 | Gi0/0 | 10.255.20.5 | HANOI-EDGE | Gi0/3 | 10.255.20.6 | Area 0 | 10.255.20.4/30 |
| 8 | DANANG-CORE-SW01 | Gi0/0 | 10.255.30.1 | DANANG-EDGE | Gi0/0 | 10.255.30.2 | Area 0 | 10.255.30.0/30 |
| 9 | DANANG-CORE-SW02 | Gi0/0 | 10.255.30.5 | DANANG-EDGE | Gi0/3 | 10.255.30.6 | Area 0 | 10.255.30.4/30 |

**OSPF Timer Defaults:** Hello=10s, Dead=40s, interface type=point-to-point (no DR/BDR election)

---

## 2. ISP eBGP Sessions / Phiên eBGP ISP

All 6 external BGP sessions to ISPs:

| # | Local Device | Local-AS | Local-IP | Local-Intf | Peer Device | Peer-AS | Peer-IP | Route-Map In | Route-Map Out |
|---|-------------|----------|----------|-----------|------------|---------|---------|-------------|--------------|
| 1 | HCMC-EDGE | 65010 | 10.255.1.1 | Gi0/1 | ISP-A | 65101 | 10.255.1.2 | RM-ISP-A-IN | RM-ISP-OUT |
| 2 | HCMC-EDGE | 65010 | 10.255.1.5 | Gi0/2 | ISP-B | 65102 | 10.255.1.6 | RM-ISP-B-IN | RM-ISP-OUT |
| 3 | HANOI-EDGE | 65020 | 10.255.2.1 | Gi0/1 | ISP-A | 65101 | 10.255.2.2 | RM-ISP-A-IN | RM-ISP-OUT |
| 4 | HANOI-EDGE | 65020 | 10.255.2.5 | Gi0/2 | ISP-B | 65102 | 10.255.2.6 | RM-ISP-B-IN | RM-ISP-OUT |
| 5 | DANANG-EDGE | 65030 | 10.255.3.1 | Gi0/1 | ISP-A | 65101 | 10.255.3.2 | RM-ISP-A-IN | RM-ISP-OUT |
| 6 | DANANG-EDGE | 65030 | 10.255.3.5 | Gi0/2 | ISP-B | 65102 | 10.255.3.6 | RM-ISP-B-IN | RM-ISP-OUT |

**BGP Timers:** Keepalive=60s, Hold=180s (default). No BFD in Phase 3.

---

## 3. IPsec Tunnel Parameters / Thông Số Đường Hầm IPsec

All 3 inter-site IPsec-protected GRE tunnels:

| # | Tunnel Name | Local Device | Local Loopback | Remote Loopback | Tunnel IP Local | Tunnel IP Remote | IKE Version | Encryption | Integrity | DH Group | PFS |
|---|------------|-------------|---------------|----------------|-----------------|-----------------|-------------|-----------|-----------|---------|-----|
| 1 | HCMC-HANOI | HCMC-EDGE | 10.254.10.1 | 10.254.20.1 | 10.253.12.1/30 | 10.253.12.2/30 | IKEv2 | AES-256 | SHA-256 | Group 14 | Yes |
| 2 | HCMC-DANANG | HCMC-EDGE | 10.254.10.1 | 10.254.30.1 | 10.253.13.1/30 | 10.253.13.2/30 | IKEv2 | AES-256 | SHA-256 | Group 14 | Yes |
| 3 | HANOI-DANANG | HANOI-EDGE | 10.254.20.1 | 10.254.30.1 | 10.253.23.1/30 | 10.253.23.2/30 | IKEv2 | AES-256 | SHA-256 | Group 14 | Yes |

**IPsec Profile Configuration Reference:**

```
! IKEv2 Proposal
crypto ikev2 proposal IKEv2-PROP
 encryption aes-cbc-256
 integrity sha256
 group 14

! IKEv2 Policy
crypto ikev2 policy IKEv2-POL
 proposal IKEv2-PROP

! IKEv2 Keyring (Pre-Shared Key — replace with cert in production)
crypto ikev2 keyring IKEv2-KEYRING
 peer HCMC-HANOI
  address 10.254.20.1
  pre-shared-key TVI-PHASE3-PSK

! IKEv2 Profile
crypto ikev2 profile IKEv2-PROF
 match identity remote address 10.254.20.1 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local IKEv2-KEYRING

! IPsec Transform Set
crypto ipsec transform-set TS-AES256-SHA256 esp-aes 256 esp-sha256-hmac
 mode transport

! IPsec Profile
crypto ipsec profile IPSEC-PROF
 set transform-set TS-AES256-SHA256
 set ikev2-profile IKEv2-PROF
 set pfs group14

! Tunnel Interface (HCMC-EDGE ↔ HANOI-EDGE)
interface Tunnel12
 description GRE-IPSEC-HCMC-HANOI
 ip address 10.253.12.1 255.255.255.252
 tunnel source Loopback0
 tunnel destination 10.254.20.1
 tunnel mode gre ip
 tunnel protection ipsec profile IPSEC-PROF
```

---

## 4. Overlay eBGP Sessions / Phiên eBGP Phủ Liên Chi Nhánh

All 3 inter-site BGP sessions running over IPsec tunnels:

| # | Local Device | Local-AS | Tunnel IP (Local) | Remote Device | Remote-AS | Tunnel IP (Remote) | Address Family | Update-Source | Route-Map Out |
|---|-------------|----------|------------------|--------------|-----------|-------------------|----------------|--------------|--------------|
| 1 | HCMC-EDGE | 65010 | 10.253.12.1 | HANOI-EDGE | 65020 | 10.253.12.2 | IPv4 Unicast | Tunnel12 | RM-INTERSITE-HCMC-OUT |
| 2 | HCMC-EDGE | 65010 | 10.253.13.1 | DANANG-EDGE | 65030 | 10.253.13.2 | IPv4 Unicast | Tunnel13 | RM-INTERSITE-HCMC-OUT |
| 3 | HANOI-EDGE | 65020 | 10.253.23.1 | DANANG-EDGE | 65030 | 10.253.23.2 | IPv4 Unicast | Tunnel23 | RM-INTERSITE-HANOI-OUT |

> [!NOTE]
> DANANG-EDGE is a BGP peer on both Tunnel13 (from HCMC) and Tunnel23 (from Hanoi). It advertises 10.30.0.0/16 to both. No iBGP or route-reflector setup is required since all sessions are eBGP.

---

## 5. BGP Summary Table / Bảng Tóm Tắt BGP

Prefix advertisement matrix across all sites:

| Site | Advertises | To ISP-A | To ISP-B | To HCMC | To Hanoi | To Da Nang |
|------|-----------|----------|----------|---------|---------|------------|
| HCMC | 10.10.0.0/16 | ✅ | ✅ | N/A | ✅ (via Tunnel12) | ✅ (via Tunnel13) |
| Hanoi | 10.20.0.0/16 | ✅ | ✅ | ✅ (via Tunnel12) | N/A | ✅ (via Tunnel23) |
| Da Nang | 10.30.0.0/16 | ✅ | ✅ | ✅ (via Tunnel13) | ✅ (via Tunnel23) | N/A |

| Site | Receives Default Route | From ISP-A (LP) | From ISP-B (LP) | Receives HCMC | Receives Hanoi | Receives Da Nang |
|------|----------------------|-----------------|-----------------|---------------|---------------|-----------------|
| HCMC | ✅ | 150 (preferred) | 100 (backup) | N/A | ✅ 10.20.0.0/16 | ✅ 10.30.0.0/16 |
| Hanoi | ✅ | 150 (preferred) | 100 (backup) | ✅ 10.10.0.0/16 | N/A | ✅ 10.30.0.0/16 |
| Da Nang | ✅ | 150 (preferred) | 100 (backup) | ✅ 10.10.0.0/16 | ✅ 10.20.0.0/16 | N/A |

**What is NEVER advertised anywhere / Những Gì Tuyệt Đối Không Quảng Bá:**

| Prefix | Description | Blocked By |
|--------|-------------|-----------|
| 10.x.1.0/24 | Management VLAN | PL-*-OUT (implicit deny) |
| 10.x.42.0/23 | Guest VLAN | PL-*-OUT (implicit deny) |
| 10.x.44.0/22 | IoT VLAN | PL-*-OUT (implicit deny) |
| 10.255.0.0/16 | WAN transit links | PL-*-OUT (implicit deny) |
| 10.254.0.0/16 | Loopback addresses | PL-*-OUT (implicit deny) |
| 10.253.0.0/16 | Tunnel addresses | PL-*-OUT (implicit deny) |
