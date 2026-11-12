# TVI Project — Phase 2 Implementation Specification

**Scope:** Layer 2 infrastructure, first-hop gateway redundancy, IPv4/IPv6 LAN services, centralized DHCP/DNS integration  
**Purpose:** Give the coding agent a controlled implementation task after Phase 0 and Phase 1 design work.

---

## 1. Mission

Implement and validate the assignment's Step 3 and Step 4:

- VLANs and access-port assignment
- 802.1Q trunking
- LACP EtherChannels
- RSTP/Rapid-PVST+ or MSTP with explicit root-bridge placement
- HSRP/VRRP first-hop redundancy
- IPv4 and IPv6 interface addressing (dual-stack)
- Centralized DHCP at HCMC HQ and DHCP relay at branch Layer-3 gateways
- DNS reachability/integration according to the approved design

Do **not** implement OSPF, BGP, IPsec/GRE, NAT, ACL security policy, QoS, or the Step 9 automation solution in this phase. Those belong to later phases. Basic management access needed to deploy and inspect devices is allowed.

The assignment explicitly requires VLANs, 802.1Q, EtherChannel, STP, HSRP/VRRP, centralized DHCP/DNS, and routed-boundary DHCP relay. See the original assignment's implementation steps and technical requirements.

## 2. Mandatory pre-implementation design gate

Before generating device configurations, inspect the actual Phase 0/1 source files in the repository. The previous completion summary is not a substitute for reading the actual diagrams, IP plans, inventory, and compatibility matrix.

Read at least:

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
- `automation/tools/validate_ip_plan.py`

If repository paths differ, locate the equivalent files and document the actual paths used.

### 2.1 Check these design risks before proceeding

1. **Large broadcast domains:** The Phase 1 summary mentions a Da Nang IoT VLAN with a `/18` (16,382 usable IPv4 addresses) and user VLANs with up to 8,190 usable addresses. Address capacity does not mean these devices should share one Layer-2 broadcast domain. A single very large IoT VLAN would undermine the project's goals of reducing broadcast storms and applying micro-segmentation. Assess whether IoT endpoints should be split into smaller VLANs/subnets by warehouse zone, device type, or trust level. Do not silently change the approved IP plan; report the issue and propose a revised mapping for approval before generating configurations.
2. **Capacity model:** Check that subnet sizing separately accounts for the stated initial 4,000+ internal users, 10,000+ IoT endpoints, guest devices, infrastructure addresses, and growth to 10,000+ users by 2030. Avoid assuming all endpoints belong in one VLAN.
3. **Redundancy:** Verify that every VLAN requiring HSRP/VRRP is present on two suitable Layer-3 gateway devices, and that the physical topology provides the required redundant links. A configured HSRP group on a single gateway is not redundancy. Identify any site or service that remains a single point of failure.
4. **DHCP service availability:** The current summary identifies `10.10.32.10` as the central DHCP target. Confirm its subnet, host, route/reachability assumptions, and whether a secondary DHCP service/failover is designed. Do not invent a second server address. Report the availability gap if only one DHCP server exists.
5. **Image/feature support:** Verify exact image names and versions from the lab, not just vendor-family assumptions. Check support for HSRPv2/VRRP, IPv6 first-hop redundancy, LACP, Rapid-PVST+/MST, DHCP relay, and required IPv6 features. Use only syntax supported by the exact image. If a feature is unsupported, document it and propose an instructor-visible alternative; do not claim it was configured or tested.
6. **Resource estimate:** The reported ~9.5 GB is the sum of node allocations, not necessarily the complete hypervisor/EVE-NG/GNS3 memory requirement. Recommend a staged boot test and record actual resource use before attempting to start every node at once.

Create `phase2-design-gate.md` with:

- Files inspected and actual image/version evidence
- Pass/fail result for each risk above
- Any proposed IP/VLAN changes, with rationale
- Unresolved decisions that block configuration

If a design issue changes VLAN IDs, subnet prefixes, gateways, or interface mapping, update the authoritative Phase 1 source files first and re-run the IP validator. Do not create conflicting duplicate IP plans.

## 3. Configuration principles

- Treat the approved Phase 1 IP/VLAN/device inventory as the single source of truth.
- Generate configuration per device, with hostname and interface descriptions.
- Use the exact interface IDs from `device-inventory.md` and the physical topology.
- Configure both ends of every trunk and Port-Channel consistently.
- Use explicit allowed-VLAN lists on trunks; do not use unrestricted `all` unless the design explicitly requires it.
- Use LACP active mode on both ends unless the exact platform requires a documented alternative.
- Assign unused access ports to the designated isolated/blackhole VLAN (VLAN 999, if confirmed in the approved plan) and administratively shut them down.
- Select and document one STP mode consistently across the switching domain. Explicitly configure primary and secondary root bridges for the relevant VLANs/instances.
- Configure HSRP/VRRP only on actual redundant Layer-3 gateway pairs.
- Use the approved virtual gateway, primary physical address, secondary physical address, group ID, priority, and tracking design from the IP plan. The summary states virtual gateway `.1`, primary `.2`, and secondary `.3`; verify those values against the actual subnet table before use.
- Use preemption and uplink tracking only where supported and consistent with the topology. A priority value alone does not prove failover works.
- Configure DHCP relay on the Layer-3 interface for each client subnet, pointing to the verified central DHCP server address. Ensure return routing will be supplied in the later routing phase; for this phase, test within the currently available connected/reachable lab paths or use a clearly documented temporary route only if necessary for service testing.
- Configure DHCP scopes with the correct subnet mask/prefix, default gateway, DNS server, excluded/static addresses, and lease settings. Never let DHCP allocate gateway, HSRP peer, network infrastructure, or statically assigned server addresses.
- For IPv6, document whether client addressing uses SLAAC, stateless DHCPv6, or stateful DHCPv6. Configure Router Advertisements and IPv6 DHCP relay only if required by the approved design and supported by the image. Do not assume IPv4 `ip helper-address` relays IPv6 DHCP.
- Do not put credentials or secrets in plaintext configuration templates, scripts, or committed files.
- Keep generated configs reproducible. Record the source inventory/IP-plan version or checksum where practical.

## 4. Required deliverables

Follow the repository's existing naming conventions. If none exist, use this suggested structure:

```text
configs/
  phase2/
    HCMC-CORE-SW01.cfg
    HCMC-CORE-SW02.cfg
    HCMC-DIST-SW01.cfg
    HCMC-DIST-SW02.cfg
    HANOI-*.cfg
    DANANG-*.cfg
    README.md

docs/
  04-layer2-ip-services/
    phase2-design-gate.md
    phase2-configuration-matrix.md
    phase2-deployment-order.md
    phase2-validation-plan.md
    phase2-test-results.md

lab/
  evidence/
    phase2/
```

The exact device list must come from the actual inventory; do not create fictitious hostnames or configs for devices that do not exist.

### 4.1 `phase2-configuration-matrix.md`

For every device, list:

- Hostname and image/version
- Relevant interfaces
- VLANs carried or served
- Access/trunk role
- Port-Channel membership and peer
- STP root/secondary role
- SVI/gateway role
- HSRP/VRRP group, virtual IP, priority, and peer
- DHCP relay targets
- IPv6 function
- Unsupported or deferred features

### 4.2 Per-device configuration files

Include only commands appropriate for that device role. At minimum, cover:

- VLAN database and names
- Access-port mode, VLAN, and descriptions
- Trunk mode, native VLAN (only if explicitly designed), allowed VLANs
- LACP Port-Channel and member interfaces
- STP mode and root priorities
- SVIs or routed interfaces for gateway devices
- HSRP/VRRP groups and tracking
- DHCP relay
- IPv4/IPv6 addressing and IPv6 RA behavior where applicable
- Safe management baseline needed for lab access

### 4.3 Deployment and rollback notes

Document a safe order, such as:

1. Save current startup/running configurations.
2. Configure VLAN database.
3. Configure STP mode and root/secondary roles.
4. Configure Port-Channels and their member links.
5. Configure trunks and access ports.
6. Configure SVIs/routed gateway interfaces and IPv4/IPv6 addressing.
7. Configure HSRP/VRRP.
8. Configure DHCP scopes and relay.
9. Verify each layer before proceeding.

The actual order may be adjusted for platform dependencies, but justify the change. Include rollback commands or restore instructions for every high-risk change.

## 5. Validation plan and required evidence

Create a test matrix with test ID, preconditions, commands/actions, expected result, actual result, pass/fail, and evidence file name.

At minimum, test:

| Test | Validation | Example verification |
|---|---|---|
| T-L2-01 | VLANs exist with correct names | `show vlan brief` |
| T-L2-02 | Trunks carry only intended VLANs | `show interfaces trunk` |
| T-L2-03 | LACP Port-Channels are bundled | `show etherchannel summary` |
| T-L2-04 | STP root and secondary are deterministic | `show spanning-tree root` / `show spanning-tree vlan <id>` |
| T-L2-05 | Unused ports are in blackhole VLAN and shut | `show interfaces status` / `show vlan brief` |
| T-L3-01 | SVI/routed interfaces have approved IPv4 addresses | `show ip interface brief` |
| T-L3-02 | IPv6 addresses and RA behavior are correct | `show ipv6 interface brief` / platform-equivalent commands |
| T-FHRP-01 | Correct active/standby gateway per VLAN | `show standby brief` or `show vrrp brief` |
| T-FHRP-02 | Gateway failover succeeds when active gateway/uplink fails | Shut the designated test link/device; verify role transition and client reachability |
| T-DHCP-01 | HQ client receives an address from the correct pool | `show ip dhcp binding` / DHCP server lease table |
| T-DHCP-02 | Branch client receives DHCP through relay | Capture/inspect lease and relay path; verify correct gateway/DNS options |
| T-DNS-01 | Clients resolve the approved test hostname | `nslookup` / `dig` |
| T-IP-01 | Clients can reach their gateway and local services | `ping` and relevant service checks |

Use commands supported by the exact platform. If a command differs, document the platform equivalent rather than fabricating output.

### Evidence rules

- Save genuine console output and screenshots from the running lab under `lab/evidence/phase2/`.
- Clearly separate `EXPECTED` examples from `ACTUAL` test output.
- Never write a test as PASS unless it was actually executed.
- Record failures, root cause, corrective change, and retest evidence.
- Capture before/after state for the HSRP/VRRP failover demonstration.

## 6. Phase 2 exit criteria

Phase 2 is complete only when all applicable items below are proven:

- [ ] Design gate reviewed; unresolved addressing/redundancy blockers are documented.
- [ ] VLANs and names match the approved VLAN plan.
- [ ] Trunks and allowed VLANs match the physical/logical design.
- [ ] LACP bundles are operational at both ends.
- [ ] STP root and secondary are explicitly controlled.
- [ ] Unused ports are isolated and shut down.
- [ ] Dual-stack interface addressing matches the approved IP plans.
- [ ] Every required HSRP/VRRP group has two real participating devices.
- [ ] Gateway failover has been executed and evidenced.
- [ ] HQ DHCP scopes allocate correct settings without overlapping reserved addresses.
- [ ] Branch DHCP relay has been tested end-to-end, subject to available routing reachability.
- [ ] DNS resolution has been tested.
- [ ] Configurations are saved and rollback instructions exist.
- [ ] No unsupported command or unverified feature is claimed as operational.

Do not proceed to OSPF/BGP implementation until the Layer 2 and IP-services tests pass or remaining blockers are explicitly accepted and recorded.

## 7. Instructions to the coding agent

Work incrementally and preserve existing work.

1. Inspect the actual Phase 0/1 files and complete the design gate.
2. Report any critical issue before generating configs. Do not silently revise the IP plan.
3. Generate Phase 2 configurations only for devices and interfaces present in the inventory.
4. Validate consistency across topology, inventory, VLAN table, IPv4 plan, IPv6 plan, and configs.
5. Run offline/static checks where possible (duplicate IPs, missing VLAN references, trunk allowed-list mismatch, unmatched Port-Channel members, HSRP virtual IP outside subnet, duplicate group IDs on a shared segment, DHCP pool overlap, reserved IP allocation).
6. If connected to the actual EVE-NG/GNS3 lab, deploy in small batches and collect real evidence. If not connected, stop at generated configs and label runtime tests `NOT RUN`.
7. Finish with a concise report: files changed, design findings, static validation results, runtime validation results, blockers, and exact next action.

**Important:** The goal is not to maximize the number of generated configuration lines. The goal is to produce a small, internally consistent, supportable configuration that matches the actual lab images and can be demonstrated reliably.
