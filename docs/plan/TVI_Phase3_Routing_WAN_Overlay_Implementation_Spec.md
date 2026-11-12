# TVI Phase 3 – Routing, WAN Edge & Inter-Site Overlay

**Document type:** Technical Implementation Specification for Coding Agent  
**Project:** TechViet Innovations (TVI) – Large Enterprise Network Design & Implementation  
**Phase:** 3 – Underlay Routing, ISP BGP, GRE over IPsec, Inter-Site Overlay  
**Status:** Ready for repository review and implementation planning  

---

## 1. Purpose

This document defines the scope, implementation rules, deliverables, and acceptance criteria for Phase 3 of the TVI enterprise network project.

Phase 3 builds on the approved Phase 0/1 design and Phase 2 Layer 2/IP Services artifacts. It must provide:

1. Intra-site IPv4 and IPv6 routing using OSPFv2 and OSPFv3, as supported by the selected images.
2. eBGP peering from TVI WAN edge routers to the ISP routers.
3. GRE over IPsec tunnels for secure inter-site transport, if confirmed by the approved topology and image capabilities.
4. An inter-site BGP overlay (MP-BGP for IPv4/IPv6 address families where supported) over the designed tunnel topology.
5. Route filtering, route preference, and failover behavior that can be explained and tested.

**Important:** This specification is an implementation contract, not permission to invent missing topology, IP addresses, AS numbers, peerings, or device capabilities. The agent must derive those from the repository's approved design artifacts and report conflicts before generating device configurations.

## 2. Source-of-Truth Files

Before implementation, inspect the current repository and use these files as the design source of truth where present:

- `docs/01-requirement-analysis/requirements.md`
- `docs/01-requirement-analysis/protocol-compatibility-matrix.md`
- `docs/02-network-design/architecture.md`
- `docs/02-network-design/design-decisions.md`
- `docs/02-network-design/logical-topology.drawio`
- `docs/02-network-design/physical-topology.drawio`
- `docs/03-ip-addressing/vlan-allocation.md`
- `docs/03-ip-addressing/ipv4-subnetting.xlsx`
- `docs/03-ip-addressing/ipv6-addressing.xlsx`
- `lab/topology/device-inventory.md`
- `docs/04-layer2-ip-services/phase2-design-gate.md`
- `docs/04-layer2-ip-services/phase2-configuration-matrix.md`
- `docs/04-layer2-ip-services/phase2-deployment-order.md`
- `docs/04-layer2-ip-services/phase2-validation-plan.md`
- `docs/04-layer2-ip-services/phase2-test-results.md`
- All Phase 2 device configurations under `configurations/`

If paths differ, locate the existing equivalent files. Do not create duplicate copies merely to match the paths above.

### 2.1 Source-of-truth rules

- Reuse the approved device hostnames, interface IDs, IP addressing, VLAN mapping, loopbacks, site identifiers, and AS numbers.
- Do not silently renumber devices or interfaces.
- Do not silently change the approved topology from full-mesh to hub-and-spoke, or vice versa.
- Do not introduce MPLS, SD-WAN controller appliances, extra routers, extra ISP links, or extra public IPs unless they already exist in the approved design or are explicitly documented as a proposed change.
- If two artifacts conflict, record the conflict in `phase3-design-gate.md`; identify the safer interpretation and request review instead of arbitrarily selecting one.

## 3. Mandatory Phase 2 Design and Runtime Gate

Phase 3 routing relies on a working Layer 2 and gateway foundation. Before claiming Phase 3 is operational, inspect and validate the following Phase 2 items.

### 3.1 HSRP VLAN mapping and STP alignment

The Phase 2 report describes HSRP active gateways as split between “even” and “odd” VLANs. The reported VLAN list is `10, 20, 30, 40, 50, 60, 70, 80, 99, 999`; nearly all service VLAN IDs are even, while VLAN 999 is a blackhole VLAN and should not have a user SVI/default gateway.

Therefore:

- Do not interpret “even/odd” literally without checking the actual `.cfg` files.
- Extract the active HSRP device and virtual IP for every routed/service VLAN at each site.
- Extract STP root primary and secondary assignments for every active VLAN.
- Ensure the STP root for a VLAN is normally the same switch that is HSRP Active for that VLAN, unless the design documents a deliberate exception.
- Ensure every active local VLAN has an intentional STP root-primary and root-secondary assignment.
- Verify that blackhole VLAN 999 has no SVI, HSRP group, DHCP pool, or routed user gateway unless a documented management/security design explicitly requires otherwise.

Record the result in `phase3-design-gate.md`. If the mapping is inconsistent, propose a minimal correction and stop before generating OSPF/BGP configurations that depend on the wrong gateway topology.

### 3.2 Core and interface prerequisites

For every site, verify from the topology and actual configurations:

- The two Layer 3 gateway devices claimed by Phase 2 exist and have the expected hostnames.
- Core-to-core Port-Channel 1 is formed from matching physical interfaces at both ends.
- LACP mode, trunk/routed mode, VLAN allow-lists, native VLAN (if any), and MTU agree at both ends.
- All routed links that will become OSPF adjacencies have IP addresses at both ends and are not accidentally configured as Layer 2 switchports.
- Loopback0 addresses are unique and match the inventory.
- No two routing interfaces use overlapping IPv4 or IPv6 prefixes.

### 3.3 Runtime readiness

Preferably run and record the Phase 2 runtime tests before Phase 3 deployment:

- EtherChannel status and member consistency.
- STP root and forwarding/blocking port state.
- HSRP Active/Standby state and gateway reachability.
- DHCP lease acquisition at HQ and both branches, including relay operation.
- IPv6 address and gateway reachability where configured.

If the lab is not yet available, Phase 3 may proceed with **configuration generation and static checks only**, but every runtime-dependent result must remain `NOT RUN – LAB REQUIRED`. Do not mark Phase 3 complete or operational until the real lab tests have been run.

## 4. Target Routing Architecture

The architecture summary supplied for Phase 0/1 describes OSPF Area 0 within sites, eBGP to dual ISPs, and an MP-eBGP inter-site overlay over IPsec. Confirm the exact design against `architecture.md`, `design-decisions.md`, and the Draw.io diagrams before implementation.

### 4.1 Underlay – intra-site routing

Implement the approved internal routing design with:

- **OSPFv2** for IPv4.
- **OSPFv3** for IPv6.
- OSPF adjacencies only on intended routed transit links within a site.
- Loopback0 reachability within the relevant site.
- Passive interfaces by default; explicitly enable adjacency only on intended router-to-router or Layer-3 transit links.
- Stable router IDs derived from the approved Loopback0/inventory plan.
- The area assignment from the approved architecture. If the design calls for Area 0 at a site, apply it consistently; do not invent extra areas.
- Explicit network/interface participation; avoid enabling OSPF on user-facing access ports or guest-facing interfaces.

Do not run OSPF across public ISP networks. The ISP is a separate routing domain and is connected using BGP at the WAN edge.

### 4.2 WAN edge – eBGP to ISPs

For each ISP peering present in the topology:

- Configure the correct local and remote AS numbers from the approved design.
- Use the assigned WAN interface addresses and peer addresses from the IP plan/inventory.
- Establish eBGP sessions only across the intended ISP-facing links.
- Apply explicit inbound and outbound prefix filters using prefix-lists and route-maps where supported.
- Advertise only approved TVI prefixes; do not advertise infrastructure, management, or loopback ranges to an ISP unless explicitly required.
- Accept only the required ISP routes/default route according to the approved routing policy.
- Define primary/backup behavior using a documented, supported mechanism (for example local preference for routes learned internally, or provider/local policy where appropriate). Do not assume that changing local preference affects outbound path selection to an external provider in every direction.
- Do not use unrestricted `redistribute connected` or `redistribute ospf` into BGP.
- Configure BGP authentication only if supported by the selected image and specified by the design; keep secrets out of tracked plaintext files.

Document whether dual ISP is implemented at all three sites or only at selected sites. Follow the approved topology; do not assume.

### 4.3 Secure inter-site overlay – GRE over IPsec

If GRE over IPsec is the approved lab implementation:

- Use the exact tunnel endpoints, tunnel source interfaces, tunnel destination addresses, and tunnel IP subnets from approved topology/IP documents.
- The GRE tunnel's outer destination must remain reachable through the ISP underlay even when overlay routes are installed.
- Prevent recursive routing to tunnel destinations. Use an explicit underlay route or another documented mechanism supported by the image.
- Apply IPsec protection to the GRE tunnel using a supported IOS/IOL/vIOS method (for example an IPsec profile and tunnel protection if the image supports it).
- Use a modern mutually supported IKE/IPsec proposal selected from the image compatibility evidence. Do not invent a cipher/authentication command without verifying platform support.
- Use placeholders or an external secret mechanism for pre-shared keys and credentials. Never commit plaintext secrets.
- Use unique tunnel interface numbers and unique point-to-point tunnel subnets from the approved addressing plan.
- For dual ISP, build only the tunnel instances shown in the approved topology. Do not create a full mesh or a second tunnel per peer merely by assumption.
- Document encryption-domain, peer identity, IKE/IPsec lifetime, transform/proposal, and routing dependencies.

If GRE over IPsec is unsupported by the selected image, document the exact unsupported feature and propose the closest demonstrable alternative without claiming GRE/IPsec is running.

### 4.4 Inter-site overlay – MP-BGP

Use the approved site-to-site BGP design over the secure tunnel interfaces:

- Confirm whether the design uses eBGP or iBGP between sites and use the approved AS relationship. The architecture summary says MP-eBGP; verify this against the actual design artifacts.
- If IPv4 and IPv6 are both routed over the overlay, configure the appropriate BGP address families and neighbor activation.
- Use the tunnel interface as the BGP update source when required by the chosen topology and platform.
- Use `next-hop-self` only where the topology requires it and document why.
- Advertise only the site prefixes approved for inter-site reachability.
- Filter routes at site boundaries; do not export Guest or other restricted subnets to every site unless the security policy explicitly permits it.
- Do not indiscriminately redistribute all OSPF routes into BGP. Use explicit prefix-lists/route-maps or a documented controlled redistribution policy.
- Ensure return paths exist. One-way reachability is not an acceptable result.

### 4.5 Routing separation

Keep the protocol roles clear:

| Component | Protocol | Responsibility |
|---|---|---|
| Intra-site IPv4 | OSPFv2 | Internal IPv4 reachability within each site |
| Intra-site IPv6 | OSPFv3 | Internal IPv6 reachability within each site |
| TVI-to-ISP | eBGP | Exchange approved external/default routes with ISP peers |
| Site-to-site overlay | MP-BGP (or the exact approved BGP mode) | Exchange approved corporate prefixes over secure tunnels |
| Secure transport | GRE over IPsec | Carry overlay routing/data securely over the ISP underlay |

Do not conflate the ISP eBGP session with the inter-site overlay BGP session. They have different peers, interfaces, policies, and purposes.

## 5. Required Design Artifacts Before Config Generation

Create `docs/05-routing-wan/phase3-design-gate.md` containing:

1. Phase 2 prerequisite audit and all exceptions.
2. Underlay adjacency matrix: local device, interface, peer device, peer interface, subnet, OSPF process/area, IPv4/IPv6 status.
3. OSPF router-ID and Loopback0 mapping.
4. WAN eBGP peer matrix: TVI device/interface/IP/ASN, ISP peer/IP/ASN, provider role, policy.
5. GRE/IPsec tunnel matrix: local endpoint, remote endpoint, tunnel subnet, source route, intended peer site, primary/backup role.
6. Inter-site BGP matrix: local/remote peer IP, local/remote ASN, address families, advertised prefixes, accepted prefixes.
7. Exact image capability references and unsupported features.
8. Assumptions, unresolved conflicts, and required human decisions.

Create `docs/05-routing-wan/phase3-routing-policy.md` containing:

- Prefix advertisement policy per site.
- Prefix filtering and route-map logic.
- Default-route handling.
- Primary/backup ISP preference.
- Inter-site reachability policy.
- Guest/IoT/Management route restrictions.
- Any controlled OSPF-to-BGP redistribution and why it is needed.

## 6. Device Configuration Deliverables

After the design gate is accepted, generate per-device configuration files under a consistent structure such as:

```text
configurations/
├── hq-hcmc/
│   ├── core/
│   └── wan/
├── branch-hanoi/
│   ├── switches/
│   └── wan/
├── branch-danang/
│   ├── switches/
│   └── wan/
└── isp/
```

Use the actual existing device layout if it differs. Do not duplicate or rename existing Phase 2 files unnecessarily.

Each configuration must:

- Preserve valid Phase 2 configuration and add only Phase 3 commands.
- Include clear section comments for OSPFv2, OSPFv3, ISP eBGP, tunnel/IPsec, and overlay BGP.
- Use actual interface IDs and addresses from the source-of-truth files.
- Include only commands supported by the exact target image/version.
- Avoid plaintext PSKs, passwords, or API tokens.
- Be accompanied by a deployment order and rollback procedure.

Also create a machine-readable inventory/peer data file if useful, but do not create a second conflicting source of truth.

## 7. Static Validation Requirements

Create `automation/tools/validate_phase3_configs.py` (or extend an existing validator without breaking it).

At minimum, statically validate:

- Every referenced device exists in the inventory.
- Every referenced interface exists in the interface map.
- No duplicate router IDs, tunnel IPs, tunnel interface IDs, or BGP neighbor definitions on the same device.
- OSPF is enabled only on intended routed interfaces.
- Passive-interface policy is present and exceptions are explicit.
- OSPFv2 and OSPFv3 address-family/interface configuration matches the IP plan.
- BGP local/remote ASNs and neighbor IPs match peer matrices.
- BGP address-family activation is explicit.
- Prefix-lists and route-maps referenced by BGP neighbors exist.
- Only approved prefixes are advertised.
- GRE tunnel destination reachability is provided through the underlay, avoiding recursive routing.
- Tunnel subnets do not overlap any LAN/WAN subnet.
- No plaintext secrets are present in tracked configuration files.
- No Phase 4/5 features (NAT, final security policy set, QoS, automation rollout) are accidentally mixed into Phase 3 unless already required as a dependency.

Static checks must report exactly what they tested. A static pass is not evidence that OSPF/BGP/IPsec works at runtime.

## 8. Runtime Verification Plan

Create `docs/05-routing-wan/phase3-validation-plan.md` with test IDs and expected outcomes. At minimum include:

| Test ID | Test | Expected result |
|---|---|---|
| T-OSPF-01 | OSPFv2 neighbor state on every intended adjacency | All intended neighbors reach FULL state |
| T-OSPF-02 | OSPFv3 neighbor state | All supported intended IPv6 adjacencies reach FULL state |
| T-OSPF-03 | Site loopback reachability | Each site router can reach required local Loopback0 addresses |
| T-OSPF-04 | Internal subnet route verification | Approved local site prefixes appear in routing table |
| T-BGP-01 | ISP eBGP sessions | Every intended ISP peer reaches Established |
| T-BGP-02 | ISP prefix policy | Only approved prefixes/default routes are accepted and advertised |
| T-IPSEC-01 | IKE/IPsec security association | Intended peers establish valid security associations |
| T-GRE-01 | GRE tunnel state and reachability | Intended tunnel interfaces are up and remote tunnel IPs are reachable |
| T-MPBGP-01 | Inter-site BGP sessions | All intended overlay peers reach Established |
| T-MPBGP-02 | Inter-site route exchange | Only approved corporate prefixes are learned at each site |
| T-E2E-01 | HQ ↔ Hanoi end-to-end | Approved test endpoints communicate in both directions |
| T-E2E-02 | HQ ↔ Da Nang end-to-end | Approved test endpoints communicate in both directions |
| T-E2E-03 | Hanoi ↔ Da Nang end-to-end | Works only if the approved topology/policy allows direct branch communication |
| T-FAIL-01 | Primary ISP/link failure | Traffic uses the approved backup path after convergence |
| T-FAIL-02 | Primary overlay tunnel failure | Traffic uses the documented alternate tunnel/path, if one is designed |
| T-SEC-01 | Restricted-prefix check | Guest/IoT/Management restrictions remain enforced |

For every test, record:

- `PASS`, `FAIL`, `NOT RUN – LAB REQUIRED`, or `BLOCKED`.
- Device and command used.
- Expected result and actual result.
- Captured CLI output or screenshot path.
- Short explanation of any failure and corrective action.

Suggested verification commands (use only commands supported by the actual image):

```text
show ip ospf neighbor
show ip route ospf
show ipv6 ospf neighbor
show ipv6 route ospf
show ip bgp summary
show bgp ipv4 unicast summary
show bgp ipv6 unicast summary
show crypto ikev2 sa
show crypto ipsec sa
show interface tunnel <id>
show ip route <remote-prefix>
show running-config | section router
ping <remote-tunnel-ip>
traceroute <remote-test-endpoint>
```

Do not fabricate CLI output. If the emulation image uses different command syntax, document the exact supported equivalent.

## 9. Deployment Order and Rollback

Create `docs/05-routing-wan/phase3-deployment-order.md`.

Recommended sequencing, subject to the actual topology:

1. Back up all current Phase 2 running configurations.
2. Confirm Phase 2 runtime gate and management reachability.
3. Configure/verify routed transit interfaces and loopbacks.
4. Configure OSPFv2 within each site and validate neighbors/routes.
5. Configure OSPFv3 within each site and validate IPv6 neighbors/routes.
6. Configure ISP-facing eBGP one link/site at a time and validate policy.
7. Configure GRE/IPsec underlay reachability and security associations.
8. Configure overlay BGP peerings one tunnel/site at a time.
9. Apply/verify prefix filters and route preferences.
10. Run end-to-end and failover tests.
11. Save configurations only after successful validation.

Rollback must state the exact commands or configuration checkpoints to remove/restore the newly added routing and tunnel sections without destroying the known-good Phase 2 baseline.

## 10. Documentation Deliverables

Create:

- `docs/05-routing-wan/phase3-design-gate.md`
- `docs/05-routing-wan/phase3-routing-policy.md`
- `docs/05-routing-wan/phase3-peer-matrix.md`
- `docs/05-routing-wan/phase3-deployment-order.md`
- `docs/05-routing-wan/phase3-validation-plan.md`
- `docs/05-routing-wan/phase3-test-results.md`
- Device-specific Phase 3 configurations under `configurations/`
- `automation/tools/validate_phase3_configs.py`
- Static validation output/evidence under `lab/evidence/phase3/`

Update the main README or project index with links to the Phase 3 documents, without rewriting unrelated sections.

## 11. Scope Boundaries

Phase 3 includes:

- OSPFv2/OSPFv3 underlay.
- ISP-facing eBGP.
- GRE over IPsec, if supported and approved.
- Inter-site MP-BGP overlay.
- Route filtering, route preference, and routing failover.

Do not implement in this phase unless explicitly required by an existing dependency:

- NAT/PAT configuration (planned for the security/WAN policy phase).
- Full NGFW/Zone-Based Firewall policy.
- Final ACL micro-segmentation policy set.
- QoS class maps/policy maps.
- ZTNA/SASE platform deployment.
- Python/Ansible mass provisioning workflow.
- EVPN-VXLAN fabric implementation if the selected image cannot support it.

## 12. Definition of Done

Phase 3 is complete only when:

1. The Phase 2 design/runtime gate is documented, and all critical inconsistencies are resolved or explicitly marked as blockers.
2. The underlay and overlay peer matrices match the topology and IP plan.
3. Device configuration files are generated for all intended routers/L3 devices.
4. Static validation passes with no unexplained errors.
5. OSPF, BGP, and IPsec/GRE runtime tests are executed in the lab, or honestly marked `NOT RUN – LAB REQUIRED`.
6. End-to-end reachability and failover have actual evidence, not just a textual claim.
7. Route filtering is verified so that restricted prefixes are not unintentionally propagated.
8. Deployment and rollback instructions are reproducible.
9. Reported configurations match the files that will be submitted.

## 13. Coding Agent Execution Prompt

Use the following prompt after placing this file in the repository at `docs/TVI_Phase3_Routing_WAN_Overlay_Implementation_Spec.md`:

> Read the complete `docs/TVI_Phase3_Routing_WAN_Overlay_Implementation_Spec.md`, the original assignment, and all Phase 0/1/2 artifacts.
>
> Begin with the Mandatory Phase 2 Design and Runtime Gate. In particular, inspect actual HSRP configurations and verify the HSRP Active VLAN mapping against STP root assignments. Do not interpret the reported “even/odd VLAN” split literally: the listed service VLAN IDs are mostly even, and VLAN 999 is a blackhole VLAN. Record any mismatch and stop before generating dependent routing configurations until the design is reconciled.
>
> Next, build the OSPF adjacency matrix, ISP eBGP peer matrix, GRE/IPsec tunnel matrix, and inter-site MP-BGP peer/prefix matrix strictly from the repository's source-of-truth files. Verify protocol and command support against the exact selected image/version.
>
> After the design gate is accepted, implement Phase 3 device-specific configurations, route policies, deployment/rollback instructions, a static validator, and the runtime validation plan/results. Preserve all existing Phase 2 files and do not commit secrets.
>
> Do not invent ASNs, IP addresses, interface IDs, ISP topology, or tunnel peerings. Do not silently change hub/spoke versus full-mesh topology. Do not claim runtime success unless commands were actually executed in the lab. Keep Phase 4/5 features out of scope.
>
> Finish with a concise report listing changed files, design decisions, static validation output, runtime tests actually executed, tests not run, and all blockers.

---

## 14. Notes for the Student

This phase should not be considered complete just because configuration files have been generated or a static parser reports success. OSPF neighbor formation, BGP session establishment, IPsec security associations, end-to-end routing, and failover must be observed in EVE-NG/GNS3/CML to claim runtime functionality.

The report should clearly distinguish:

- **Designed:** documented in architecture and peer matrices.
- **Generated:** configuration text exists.
- **Statically validated:** files passed automated consistency checks.
- **Runtime verified:** actual devices formed adjacencies/tunnels and passed tests.

These are four different levels of completion and must not be conflated.
