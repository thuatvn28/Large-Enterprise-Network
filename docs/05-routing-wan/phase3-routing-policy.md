# Phase 3 Routing Policy — WAN & Inter-site BGP
# Chính Sách Định Tuyến Pha 3 — WAN & BGP Liên Chi Nhánh

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — BGP Routing Policy  
**Branch:** `feature/phase0-phase1-network-design`  
**Date:** 2026-11-12  
**Status:** ✅ Policy Approved — Pending Lab Execution

---

## 1. Inbound ISP Policy / Chính Sách Nhận Từ ISP

**Rule:** Accept **default route only** (`0.0.0.0/0`) from both ISPs. All other prefixes received from ISPs MUST be denied.

| ISP | Peer-AS | Local-Pref | Role | Action |
|-----|---------|-----------|------|--------|
| ISP-A | 65101 | **150** | Primary | Accept default route; set local-preference 150 |
| ISP-B | 65102 | **100** | Backup | Accept default route; set local-preference 100 |

- ISP-A is the **preferred path** (higher local-preference wins in BGP best-path selection).
- ISP-B is the **backup path** — traffic shifts automatically if ISP-A session drops.
- Route-maps `RM-ISP-A-IN` and `RM-ISP-B-IN` enforce filtering and local-pref assignment.

```
! HCMC-EDGE — Inbound route-map for ISP-A
ip prefix-list PL-DEFAULT seq 5 permit 0.0.0.0/0

route-map RM-ISP-A-IN permit 10
 match ip address prefix-list PL-DEFAULT
 set local-preference 150

route-map RM-ISP-A-IN deny 20
 ! deny all other prefixes

route-map RM-ISP-B-IN permit 10
 match ip address prefix-list PL-DEFAULT
 set local-preference 100

route-map RM-ISP-B-IN deny 20
 ! deny all other prefixes
```

---

## 2. Outbound to ISP Policy / Chính Sách Quảng Bá Ra ISP

**Rule:** Advertise **only the site aggregate prefix** to ISPs using explicit `network` statements.  
`redistribute connected` and `redistribute ospf` are **strictly prohibited**.

| Site / Chi Nhánh | Prefix Advertised / Tiền Tố Quảng Bá | Method |
|-----------------|--------------------------------------|--------|
| HCMC | 10.10.0.0/16 | `network 10.10.0.0 mask 255.255.0.0` |
| Hanoi | 10.20.0.0/16 | `network 10.20.0.0 mask 255.255.0.0` |
| Da Nang | 10.30.0.0/16 | `network 10.30.0.0 mask 255.255.0.0` |

```
! HCMC-EDGE — Outbound prefix-list and route-map for ISPs
ip prefix-list PL-OVERLAY-OUT seq 10 permit 10.10.0.0/16

route-map RM-ISP-OUT permit 10
 match ip address prefix-list PL-OVERLAY-OUT

! Applied to both ISP neighbors (outbound)
router bgp 65010
 network 10.10.0.0 mask 255.255.0.0
 neighbor 10.255.1.2 route-map RM-ISP-OUT out
 neighbor 10.255.1.6 route-map RM-ISP-OUT out
```

> [!CAUTION]
> Do NOT use `redistribute connected` or `redistribute ospf` into BGP. This would leak Guest (10.x.42.0/23), IoT (10.x.44.0/22), and Management (10.x.1.0/24) prefixes to the Internet.

---

## 3. Route Filtering Table / Bảng Lọc Tuyến

| Direction / Hướng | Prefix / Tiền Tố | Action / Hành Động | Reason / Lý Do |
|-------------------|-----------------|-------------------|-----------------|
| ISP → Local (Inbound) | 0.0.0.0/0 | ✅ PERMIT | Accept default route |
| ISP → Local (Inbound) | Any other prefix | ❌ DENY | Only default route needed from ISP |
| Local → ISP (Outbound) | 10.10.0.0/16 (HCMC) | ✅ PERMIT | Site aggregate only |
| Local → ISP (Outbound) | 10.20.0.0/16 (Hanoi) | ✅ PERMIT | Site aggregate only |
| Local → ISP (Outbound) | 10.30.0.0/16 (Da Nang) | ✅ PERMIT | Site aggregate only |
| Local → ISP (Outbound) | 10.x.1.0/24 (Mgmt) | ❌ DENY | Management isolation |
| Local → ISP (Outbound) | 10.x.42.0/23 (Guest) | ❌ DENY | Security — guest isolation |
| Local → ISP (Outbound) | 10.x.44.0/22 (IoT) | ❌ DENY | Security — IoT isolation |
| Local → ISP (Outbound) | Any other subnet | ❌ DENY | Implicit deny — only /16 aggregates |
| Inter-site BGP (Outbound) | 10.10.0.0/16 | ✅ PERMIT | HCMC aggregate to Hanoi & Da Nang |
| Inter-site BGP (Outbound) | 10.20.0.0/16 | ✅ PERMIT | Hanoi aggregate to HCMC & Da Nang |
| Inter-site BGP (Outbound) | 10.30.0.0/16 | ✅ PERMIT | Da Nang aggregate to HCMC & Hanoi |
| Inter-site BGP (Outbound) | 10.x.42.0/23 (Guest) | ❌ DENY | No inter-site guest routing |
| Inter-site BGP (Outbound) | 10.x.44.0/22 (IoT) | ❌ DENY | No inter-site IoT routing |
| Inter-site BGP (Outbound) | 10.x.1.0/24 (Mgmt) | ❌ DENY | Management plane isolation |

---

## 4. Inter-site BGP Policy / Chính Sách BGP Liên Chi Nhánh

**Rule:** Advertise only the site /16 aggregate over IPsec tunnels. Specific subnets (Guest, IoT, Management) MUST be explicitly denied.

### HCMC Outbound to Inter-site Peers

```
ip prefix-list PL-HCMC-OUT seq 5 permit 10.10.0.0/16
ip prefix-list PL-HCMC-OUT seq 10 deny 0.0.0.0/0 le 32

route-map RM-INTERSITE-HCMC-OUT permit 10
 match ip address prefix-list PL-HCMC-OUT
```

### Hanoi Outbound to Inter-site Peers

```
ip prefix-list PL-OVERLAY-OUT seq 10 permit 10.20.0.0/16

route-map RM-INTERSITE-HANOI-OUT permit 10
 match ip address prefix-list PL-OVERLAY-OUT
```

### Da Nang Outbound to Inter-site Peers

```
ip prefix-list PL-OVERLAY-OUT seq 10 permit 10.30.0.0/16

route-map RM-INTERSITE-DANANG-OUT permit 10
 match ip address prefix-list PL-OVERLAY-OUT
```

**Explicitly Denied Subnets / Tiền Tố Bị Từ Chối:**

| Subnet Type | HCMC | Hanoi | Da Nang |
|------------|------|-------|---------|
| Guest | 10.10.42.0/23 | 10.20.42.0/23 | 10.30.86.0/23 |
| IoT | 10.10.36.0/22 | 10.20.36.0/22 | 10.30.0.0/18 |
| Management | 10.10.44.0/24 | 10.20.44.0/24 | 10.30.88.0/24 |

Only site aggregates are advertised: `10.10.0.0/16`, `10.20.0.0/16`, and `10.30.0.0/16`; their more-specific prefixes do not appear in BGP. These aggregates include the guest, IoT, and management address space, so prefix filtering alone does not isolate those VLANs. The IPv4 and IPv6 SVI ACLs enforce the actual access boundaries.

For IPv6 MP-BGP, each edge accepts only `::/0` from its ISP peers, accepts only the two remote site `/48` aggregates from tunnel peers, and advertises only its own site `/48` aggregate to both ISP and tunnel peers. The `/48` summaries likewise require SVI ACLs for VLAN isolation.

---

## 5. Local Preference Policy / Chính Sách Local Preference

| ISP | Local-Pref | Behavior |
|-----|-----------|----------|
| ISP-A (AS 65101) | **150** | Preferred path for all outbound Internet traffic |
| ISP-B (AS 65102) | **100** | Backup path; used only when ISP-A is down |

- Local preference is a **local** BGP attribute, not propagated to eBGP peers.
- Higher local-preference = preferred exit point.
- Failover is **automatic**: when ISP-A BGP session drops, the default route via ISP-B (local-pref 100) becomes the best path.

```
! ISP-A inbound — set local-pref 150
route-map RM-ISP-A-IN permit 10
 match ip address prefix-list PL-DEFAULT
 set local-preference 150

! ISP-B inbound — set local-pref 100
route-map RM-ISP-B-IN permit 10
 match ip address prefix-list PL-DEFAULT
 set local-preference 100
```

---

## 6. MED / AS-PATH Notes / Ghi Chú MED & AS-PATH

> [!NOTE]
> **No MED manipulation** is performed in Phase 3.
>
> - MED (Multi-Exit Discriminator) is used to influence **inbound** traffic from a peer AS. Since we have no requirement to control how ISPs route traffic toward our sites, MED is left at default (not set).
> - AS-PATH prepending is not configured in Phase 3. All outbound paths are equal from the ISP perspective.
> - These attributes are reserved for future phases if traffic engineering requirements emerge.

---

## 7. BGP Community Notes / Ghi Chú BGP Community

> [!NOTE]
> **BGP Communities are NOT used in Phase 3.**
>
> This section is a placeholder for future implementation:
> - Standard communities (e.g., `no-export`, `no-advertise`) may be applied in Phase 4+ for traffic engineering.
> - Large BGP communities or ISP-specific communities (e.g., for blackholing) are not configured.
> - Community-based local-preference adjustment from ISP (if supported) is not in scope.

---

## 8. Implementation Notes / Ghi Chú Triển Khai

### Named Objects Reference

| Object Type | Name | Used On | Purpose |
|------------|------|---------|---------|
| Prefix-list | `PL-DEFAULT` | All EDGE routers | Match 0.0.0.0/0 from ISP |
| Prefix-list | `PL-HCMC-OUT` | HCMC-EDGE | Outbound filter — ISP & inter-site |
| Prefix-list | `PL-HANOI-OUT` | HANOI-EDGE | Outbound filter — ISP & inter-site |
| Prefix-list | `PL-DANANG-OUT` | DANANG-EDGE | Outbound filter — ISP & inter-site |
| Route-map | `RM-ISP-A-IN` | All EDGE (ISP-A neighbor) | Accept default, set local-pref 150 |
| Route-map | `RM-ISP-B-IN` | All EDGE (ISP-B neighbor) | Accept default, set local-pref 100 |
| Route-map | `RM-ISP-OUT` | All EDGE (ISP neighbors) | Permit only site /16 outbound |
| Route-map | `RM-INTERSITE-HCMC-OUT` | HCMC-EDGE (tunnel peers) | Permit only 10.10.0.0/16 |
| Route-map | `RM-INTERSITE-HANOI-OUT` | HANOI-EDGE (tunnel peers) | Permit only 10.20.0.0/16 |
| Route-map | `RM-INTERSITE-DANANG-OUT` | DANANG-EDGE (tunnel peers) | Permit only 10.30.0.0/16 |

### BGP Configuration Summary (HCMC-EDGE Example)

```
router bgp 65010
 bgp router-id 10.254.10.1
 bgp log-neighbor-changes
 !
 ! Aggregate prefix — must exist in routing table
 network 10.10.0.0 mask 255.255.0.0
 !
 ! ISP-A neighbor
 neighbor 10.255.1.2 remote-as 65101
 neighbor 10.255.1.2 description ISP-A-PRIMARY
 neighbor 10.255.1.2 route-map RM-ISP-A-IN in
 neighbor 10.255.1.2 route-map RM-ISP-OUT out
 !
 ! ISP-B neighbor
 neighbor 10.255.1.6 remote-as 65102
 neighbor 10.255.1.6 description ISP-B-BACKUP
 neighbor 10.255.1.6 route-map RM-ISP-B-IN in
 neighbor 10.255.1.6 route-map RM-ISP-OUT out
 !
 ! Inter-site neighbors (over IPsec tunnels)
 neighbor 10.253.12.2 remote-as 65020
 neighbor 10.253.12.2 description HANOI-EDGE-OVERLAY
 neighbor 10.253.12.2 route-map RM-INTERSITE-HCMC-OUT out
 !
 neighbor 10.253.13.2 remote-as 65030
 neighbor 10.253.13.2 description DANANG-EDGE-OVERLAY
 neighbor 10.253.13.2 route-map RM-INTERSITE-HCMC-OUT out
```
