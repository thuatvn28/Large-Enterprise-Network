# TVI Phase 4 – Security, NAT, QoS & Network Automation

**Document type:** Technical Implementation Specification for Coding Agent  
**Project:** TechViet Innovations (TVI) – Large Enterprise Network Design & Implementation  
**Phase:** 4 – Security & Hardening, Internet Edge/NAT, QoS, Infrastructure Automation  
**Status:** Ready for repository review and implementation planning  

---

## 1. Purpose

This specification defines the implementation scope and acceptance criteria for the remaining security, traffic-engineering, and automation requirements of the TVI enterprise network.

Phase 4 must implement and/or demonstrate:

1. Least-privilege traffic filtering between Corporate, Guest, IoT, Server/Data Center, Management, Voice, and WAN/VPN networks.
2. Internet access using NAT/PAT at the approved WAN edges, with dual-ISP behavior consistent with the existing Phase 3 BGP design.
3. Layer 2 security hardening: DHCP Snooping, Dynamic ARP Inspection (DAI), Port Security, BPDU Guard, storm control, and unused-port handling, where supported by the selected images.
4. Zone-based firewall or equivalent edge filtering where supported by the platform.
5. QoS classification, marking, and WAN egress queuing, especially prioritizing VoIP (DSCP EF) and handling video (DSCP AF31) as required by the assignment checklist.
6. Network automation using Python (Netmiko/NAPALM) or Ansible, including inventory, credential handling, baseline/VLAN provisioning, configuration backups, interface-state capture, logging, error handling, and repeatable execution.
7. Static checks and runtime test procedures with honest separation between generated configuration, static validation, and tests actually executed in EVE-NG/GNS3/CML.

This specification is an implementation contract. It does not authorize inventing IP addresses, server ports, device capabilities, trust relationships, or undocumented business flows.

## 2. Assignment Traceability

Map the implementation to the original assignment requirements:

| Assignment requirement | Phase 4 implementation |
|---|---|
| Step 7 – Security & Hardening | ACLs/zone policies, Guest isolation, NAT overload, DHCP Snooping, DAI, secure management |
| Step 8 – Quality of Service | Classify/mark/prioritize simulated VoIP over WAN; document video treatment |
| Step 9 – Network Automation | Python Netmiko/NAPALM or Ansible for baseline, VLANs, backups, telemetry/output capture, logs |
| Target security posture | Micro-segmentation, NGFW concepts, ZTNA/SASE design alignment |
| Target scale and user groups | Preserve distinct Corporate, Guest, IoT, Server, Management, Voice, and remote-access policies |

Do not claim that a lab ACL is a complete commercial NGFW, SASE, or ZTNA implementation. Where the selected virtual image cannot implement those platforms, document the target architecture and demonstrate the nearest supported network control (for example, explicit ACL/zone-policy segmentation) without misrepresenting it as a full ZTNA/SASE service.

## 3. Source-of-Truth and Mandatory Design Gate

Before changing configuration, inspect the current repository and use existing approved artifacts as the source of truth. At minimum inspect:

- `docs/01-requirement-analysis/requirements.md`
- `docs/01-requirement-analysis/protocol-compatibility-matrix.md`
- `docs/02-network-design/architecture.md`
- `docs/02-network-design/design-decisions.md`
- `docs/02-network-design/logical-topology.drawio`
- `docs/02-network-design/physical-topology.drawio`
- `docs/03-ip-addressing/vlan-allocation.md`
- IPv4 and IPv6 addressing workbooks
- `lab/topology/device-inventory.md`
- Phase 2 design, configuration, deployment, validation, and test-result documents
- Phase 3 design gate, routing policy, peer matrix, deployment, validation, test results, and all Phase 3 device configurations
- Existing validation scripts and repository conventions

If file paths differ, locate the existing equivalent files. Do not create duplicate sources of truth.

### 3.1 Required Phase 2/3 prerequisite audit

Create `docs/06-security-qos-automation/phase4-design-gate.md` before generating Phase 4 configurations. Record:

1. Whether Phase 2 runtime tests were actually run. In particular: HSRP/VRRP state, STP root alignment, EtherChannel state, DHCP leases at all sites, DHCP Relay, and IPv6 gateway reachability.
2. Whether Phase 3 runtime tests were actually run. In particular: OSPFv2/v3 adjacency, BGP ISP peers, inter-site BGP peers, IPsec/IKE state, tunnel reachability, route propagation, and return paths.
3. Which WAN interfaces are `ip nat outside`, which LAN/inside interfaces are `ip nat inside`, and how the two ISP paths are represented in the existing topology.
4. Which prefixes are reachable over the VPN overlay and must be exempted from Internet NAT, if required by the actual GRE/IPsec implementation.
5. Current VLAN IDs, IPv4/IPv6 prefixes, gateway addresses, DHCP scopes, DNS addresses, voice endpoints, server addresses, management subnets, and ISP peer addresses.
6. Exact image/OS support for ACLs, object-groups (if used), zone-based firewall, NAT route-map/overload, IP SLA/object tracking (if proposed), QoS MQC commands, DHCP Snooping, DAI, and Port Security.
7. Any unsupported feature and the closest demonstrable alternative. Never claim a feature is supported solely because its syntax resembles Cisco IOS.

**Gate rule:** If required routing or tunnel reachability is not operational, configurations may be generated and statically validated, but end-to-end security/NAT/QoS runtime results must remain `NOT RUN – LAB REQUIRED` or `BLOCKED BY PHASE 2/3`. Do not report successful Internet/VPN behavior without live tests.

### 3.2 Do not silently modify the approved design

- Do not renumber existing networks or change VLAN IDs without a documented change request.
- Do not assume every VLAN exists at every site. Use the approved VLAN/site mapping.
- Do not expose Guest, IoT, or Management prefixes to the public ISP unless explicitly required.
- Do not advertise private/internal prefixes to an ISP unless the documented design specifically requires it.
- Do not add public IP addresses, servers, firewall appliances, WAN routers, or management networks that are absent from the approved inventory.
- Do not weaken existing Phase 2 or Phase 3 controls to make a test pass.
- Preserve Phase 2 and Phase 3 configurations; use clearly named add-on files or controlled templates if the repository convention requires them.

## 4. Security Architecture and Policy

### 4.1 Security zones

Use the zones already documented in `architecture.md`. The expected policy domains include the following logical roles; map them to actual VLANs/subnets from the repository rather than assuming a new addressing plan:

- **Corporate:** employee and business-user endpoints.
- **Guest:** visitors; internet-only access.
- **IoT/Logistics:** scanners, RFID, cameras, warehouse automation, and other approved IoT endpoints.
- **Server/Data Center:** approved application, DHCP, DNS, and infrastructure services.
- **Management:** switch/router management and automation control plane.
- **Voice:** IP phones and voice services.
- **WAN/VPN:** ISP-facing and encrypted inter-site transport.

Create a policy matrix in `phase4-security-policy.md`. Each row must identify source zone, destination zone, permitted service/port (when known), action, enforcement point, and rationale.

### 4.2 Minimum policy outcomes

At minimum, policy design must satisfy:

| Source | Destination | Required outcome |
|---|---|---|
| Guest | Corporate / Management / Server internal applications | Deny |
| Guest | Internet | Permit only as required for guest access |
| IoT | Management | Deny except explicitly documented management/control flows |
| IoT | Approved IoT broker/application/services | Permit only documented required flows |
| IoT | General Corporate user subnets | Deny by default |
| Corporate | Approved internal applications | Permit according to documented business requirements |
| Corporate | Management device plane | Deny for ordinary users; permit only from approved admin/automation sources |
| Management | Network-device management plane | Permit only required protocols (prefer SSHv2, HTTPS, SNMPv3 where supported) |
| Voice | Approved call-control/DNS/DHCP services | Permit required documented flows |
| WAN/ISP | Internal private networks | Deny unsolicited inbound access by default |

Do not invent application port numbers. If a service/port is not specified in repository documentation, mark it `NEEDS CONFIRMATION` rather than opening broad ranges. Include established/related return-traffic handling only where the selected ACL/firewall platform supports it and explain the behavior.

### 4.3 Enforcement placement

- Enforce inter-VLAN controls at the actual Layer 3 gateway/core or firewall boundary shown in the topology.
- Enforce Internet-edge controls at the approved WAN edge.
- Keep Management access restricted to the documented management source subnet(s).
- Apply Guest isolation at the closest suitable L3 boundary; do not rely only on hiding VLANs or disabling switchports.
- Use per-interface ACLs or zone-based policies only if supported by the exact image and consistent with the current interface roles.
- Avoid applying conflicting ACLs to the same interface/direction. Document ACL attachment points and direction in a device/interface matrix.

### 4.4 Layer 2 hardening review

Audit Phase 2 configurations and fill gaps without duplicating or conflicting commands:

- DHCP Snooping enabled only for intended VLANs; trusted ports limited to legitimate DHCP server/uplink paths.
- DAI enabled only for VLANs where valid DHCP snooping bindings or approved ARP ACLs exist; trusted interfaces narrowly scoped.
- Port Security on appropriate endpoint-facing access ports, with documented maximum MAC count and violation action.
- PortFast and BPDU Guard on endpoint access ports, not inter-switch trunks.
- Storm control on edge/access ports with thresholds justified for endpoint types.
- Unused switchports placed in VLAN 999 (or the approved blackhole VLAN) and administratively shutdown.
- Telnet and insecure management services disabled where supported; use SSHv2 and secure management protocols.

Do not blindly enable DAI on statically addressed infrastructure/server VLANs without a binding/ARP ACL strategy. Record exceptions and their rationale.

## 5. NAT/PAT and Dual-ISP Internet Access

### 5.1 NAT design

Create `phase4-nat-design.md` identifying:

- Actual inside and outside interfaces per WAN edge.
- Which approved internal prefixes are allowed to use Internet NAT.
- NAT overload/PAT behavior for ISP-A and ISP-B.
- How the active ISP route is selected by the existing BGP policy.
- Whether the platform needs separate NAT statements, route-maps, or tracking for each WAN path.
- Any NAT exemption needed for GRE/IPsec or other inter-site private traffic, based on the actual tunnel design.

Use only the approved internal address pools. Do not translate Guest/IoT/Management traffic merely because a broad `permit any` access-list would make Internet tests pass. Define explicit source-prefix policy.

### 5.2 NAT and VPN interaction

- Determine whether the GRE tunnel's outer packets are encrypted by tunnel protection/IPsec and whether NAT traversal is relevant in the actual topology.
- Ensure private inter-site traffic is not unintentionally source-NATed before reaching the VPN overlay.
- Prevent NAT rules from translating tunnel endpoint traffic incorrectly.
- Document NAT order/selection and platform-specific behavior.
- Never add NAT exemption commands without verifying the selected image's syntax and the actual crypto design.

### 5.3 ISP failover

- Reuse Phase 3 BGP primary/backup policy. Do not invent a second unrelated failover mechanism.
- Test that outbound internet traffic selects ISP-A under normal conditions and uses ISP-B after ISP-A is withdrawn or its peer/link is intentionally failed.
- Verify NAT translations use the expected egress path after failover.
- Do not claim inbound public-service failover unless the public addressing and provider routing design supports it.

## 6. QoS Design and Configuration

Create `phase4-qos-design.md` with an end-to-end QoS policy and an interface attachment matrix.

### 6.1 Classification and marking

- Identify actual voice endpoints, phone access ports, voice VLANs, and WAN interfaces from the inventory and Phase 2/3 configurations.
- Mark voice RTP traffic as **DSCP EF (46)** at a trusted boundary or preserve an already trusted EF marking. Do not trust arbitrary EF markings from untrusted user ports.
- Treat video as **DSCP AF31** where required by the assignment checklist and supported by the selected image.
- Define a default/best-effort class for other data.
- Document whether markings are trusted, remarked, or cleared at each boundary.

### 6.2 Queuing and WAN policy

- Apply QoS to the actual WAN egress interfaces where congestion can occur.
- Give voice a bounded priority treatment (for example, a low-latency priority queue) with a documented bandwidth/priority limit; avoid an unlimited strict-priority queue that can starve other traffic.
- Provide appropriate bandwidth allocation for video and best-effort data based on the lab's available bandwidth model.
- Ensure policy is applied to every intended WAN egress path, including the backup ISP where applicable.
- Verify syntax and hardware/software support for the exact image. Some virtual images accept MQC syntax but do not emulate hardware queueing accurately; document that limitation.

### 6.3 QoS verification

The test plan must inspect policy counters and DSCP values. If the emulator cannot produce realistic congestion/jitter, report the limitation and demonstrate classification/marking/counters without claiming a production-grade latency guarantee.

## 7. Network Automation Implementation

### 7.1 Tool selection

Inspect the repository first. Reuse an existing automation framework if one has already been selected. If none exists, use **Python + Netmiko + PyYAML** as the default implementation because the assignment provides a Python starter path. Ansible is acceptable if the repository already uses it or the team explicitly selects it.

### 7.2 Required repository structure

Adapt to existing conventions, but provide an equivalent structure:

```text
automation/
├── inventory.yaml
├── group_vars/                 # optional, no plaintext secrets
├── templates/                  # Jinja2 or structured config templates
├── scripts/
│   └── auto_provision.py
├── tools/
│   ├── validate_automation.py
│   └── ...
├── tests/
│   └── test_auto_provision.py
├── backups/
│   └── .gitkeep
└── logs/
    └── .gitkeep
```

Do not duplicate the existing `automation/tools/` directory. Fit the project structure that already exists.

### 7.3 Inventory and credentials

- Device hostname, management IP, `device_type`, SSH port, site, role, and platform should be defined in an external YAML inventory or Ansible inventory.
- Credentials must be supplied using environment variables, interactive `getpass`, or Ansible Vault.
- Never put plaintext username/password/enable secret/PSK/API token in tracked `.py`, `.yml`, `.yaml`, `.cfg`, `.md`, or test fixtures.
- Provide `.env.example` with variable names only and add real `.env`/secret files to `.gitignore`.
- Do not print secrets in logs or exceptions.
- For devices that require an enable secret, handle it securely and document the method.

### 7.4 Required automation tasks

Implement all applicable assignment requirements:

1. Load and validate external inventory.
2. Prompt for credentials once or read them securely from environment variables.
3. Connect to each target device over SSH with configurable timeout/retry behavior.
4. Capture `show running-config` and `show ip interface brief` before changes.
5. Save timestamped backups under `automation/backups/` using a safe filename convention.
6. Push baseline configuration to designated core/access switches: AAA (only if a valid approved AAA server/method exists; otherwise use a documented local fallback), NTP, Syslog, and login/banner policy. Do not invent NTP/Syslog server IPs.
7. Dynamically create/update the standard VLANs from an external input payload: VLAN 10 Executive, VLAN 20 Engineering, VLAN 30 Logistics, VLAN 99 Management, but first reconcile those names with the repository's approved VLAN naming convention. Do not overwrite site-specific VLAN intent.
8. Capture `show running-config` and `show ip interface brief` after changes.
9. Save timestamped post-change state and configuration backups.
10. Log success, skipped/idempotent changes, authentication failures, timeouts, command errors, and unexpected exceptions.
11. Disconnect cleanly from every device, including when a task fails.

Note: the assignment's sample Python code writes a backup before pushing configuration. This implementation should preserve a pre-change backup and also capture a post-change backup so that both states are available.

### 7.5 Idempotency, safety, and error handling

- Re-running the script must not create duplicate VLANs or repeatedly alter already compliant configuration.
- Prefer structured checks/current-state comparison or vendor-supported idempotent modules over blind command replay.
- Fail per-device without terminating the entire fleet run; continue to the next device and summarize failures.
- Use clear timeouts and catch Netmiko timeout/authentication exceptions separately.
- Avoid automatically saving startup-config until post-change validation succeeds, unless the operator explicitly selects a save option.
- Provide a dry-run/plan mode where feasible.
- Never run destructive commands or broad config replacement as a default behavior.
- Unit tests must mock SSH/device interactions; tests must not require reachable routers.

### 7.6 Automation test requirements

Create tests for:

- Valid and invalid inventory parsing.
- Missing/invalid credential handling without leaking secrets.
- VLAN payload validation and duplicate VLAN handling.
- Idempotent behavior on an already-compliant device.
- Pre-change and post-change backup naming/content handling.
- Authentication failure and connection timeout handling.
- One-device failure while other devices continue.
- Logging content without secrets.

## 8. Required Deliverables

Create or update the following documentation under `docs/06-security-qos-automation/`:

1. `phase4-design-gate.md` – prerequisite audit, compatibility, unresolved issues, approvals.
2. `phase4-security-policy.md` – zones, least-privilege policy matrix, ACL/firewall attachment points.
3. `phase4-nat-design.md` – NAT inside/outside, overload policy, VPN exemptions, ISP failover.
4. `phase4-qos-design.md` – DSCP classes, trust boundaries, WAN policy and interface matrix.
5. `phase4-automation-design.md` – tool choice, inventory/credential model, workflows and security.
6. `phase4-deployment-order.md` – staged implementation and rollback.
7. `phase4-validation-plan.md` – static and runtime tests with IDs, commands and expected outputs.
8. `phase4-test-results.md` – actual results only; use `NOT RUN – LAB REQUIRED` for tests not executed.

Configuration/code artifacts should fit existing repository conventions. Expected outputs include:

- Per-device security/ACL/zone-policy and NAT configuration add-ons.
- Per-device QoS configuration add-ons for intended WAN interfaces.
- Automation inventory example without credentials.
- Python script or Ansible playbook, templates/input payload, requirements file/role metadata, unit tests, and README instructions.
- Static validator(s) for security/NAT/QoS configuration consistency where useful.

## 9. Deployment Order and Rollback

Use a staged order; do not apply all policies at once:

1. Complete design gate and approve policy matrices.
2. Back up current running configurations from all affected devices.
3. Implement and verify Layer 2 hardening on a small test/access segment first.
4. Implement inter-VLAN ACL/zone policies in a controlled order; keep an authorized management path available.
5. Implement NAT/PAT and verify both normal and backup ISP egress.
6. Verify VPN/inter-site traffic is not accidentally NATed or blocked.
7. Apply QoS markings at trusted edges and queuing on WAN egress.
8. Run automation in dry-run mode, then against one test device, then a limited device group, then the approved fleet.
9. Capture post-change state, verify service reachability, and save startup configuration only after approval.

For every stage, document a rollback command/file and the exact condition that triggers rollback. Ensure an out-of-band or console recovery method exists before changing management ACLs or WAN-edge firewall policies.

## 10. Static Validation Requirements

Create `automation/tools/validate_phase4_configs.py` or extend existing validators without breaking Phase 0–3 checks.

At minimum validate:

### Security
- Every ACL/policy references known VLANs, interfaces, and prefixes.
- Guest cannot reach Corporate, Management, or protected internal server prefixes, except explicitly approved guest services.
- IoT cannot reach general Corporate or Management ranges except explicit approved flows.
- Management device access is limited to approved source ranges and secure protocols.
- ACLs are attached to the intended interface/direction and no interface has unintended conflicting ACLs.
- DHCP Snooping/DAI/Port Security trust settings are restricted to intended ports/VLANs.
- No plaintext secrets exist in tracked files.

### NAT
- NAT inside/outside roles match the actual device interface matrix.
- NAT source policies include only approved internal prefixes.
- Guest/IoT/Management inclusion/exclusion follows the approved policy.
- VPN/tunnel traffic has the required NAT exemption or is otherwise demonstrably protected by the design.
- ISP-A and ISP-B NAT behavior matches the BGP egress design.

### QoS
- EF voice classification/marking exists at the intended trust boundary.
- AF31 video handling exists where required.
- QoS policies are attached to the intended WAN egress interfaces.
- No unsupported or unreferenced class-map/policy-map names are present.

### Automation
- Inventory has no duplicate hostnames or management IPs unless explicitly documented.
- No plaintext credentials are tracked.
- Required command capture, backup, logging, exception handling, and disconnect paths exist.
- Unit tests run offline and are deterministic.

A static pass only validates source/config consistency. It does not prove firewall behavior, NAT translations, QoS queue performance, or automation against live devices.

## 11. Runtime Verification Plan

Create `phase4-validation-plan.md` with test IDs, setup, commands, expected results, actual results, evidence path, and status. Include at minimum:

| Test ID | Test | Expected result |
|---|---|---|
| T-SEC-01 | Guest-to-Corporate reachability | Denied |
| T-SEC-02 | Guest-to-Management reachability | Denied |
| T-SEC-03 | Guest Internet access | Permitted according to policy |
| T-SEC-04 | IoT-to-Corporate reachability | Denied except approved flows |
| T-SEC-05 | IoT-to-approved-service reachability | Only documented services permitted |
| T-SEC-06 | Unauthorized management SSH attempt | Denied |
| T-SEC-07 | DHCP Snooping/DAI/Port Security behavior | Rogue DHCP/ARP or unauthorized MAC behavior blocked where supported |
| T-NAT-01 | Corporate client Internet access | Private source translated to approved egress address |
| T-NAT-02 | ISP-A failure | Internet egress recovers through ISP-B; NAT uses backup path |
| T-NAT-03 | Inter-site VPN traffic with NAT enabled | Private site-to-site traffic remains reachable and is not incorrectly translated |
| T-QOS-01 | Voice packet marking | Voice traffic is DSCP EF (46) at the intended boundary |
| T-QOS-02 | Video marking | Video traffic uses DSCP AF31 where required |
| T-QOS-03 | WAN policy counters | Voice class/policy counters increment on intended WAN egress |
| T-AUTO-01 | Inventory and credential loading | Valid inventory loads; secrets are not printed or stored in plaintext |
| T-AUTO-02 | Baseline/VLAN provisioning | Approved VLANs/baseline are configured on intended devices |
| T-AUTO-03 | Idempotency | Second run produces no unnecessary configuration changes |
| T-AUTO-04 | Pre/post backups | Both snapshots are saved with timestamps |
| T-AUTO-05 | Failure handling | Timeout/auth failure is logged; remaining devices are still processed |

Use actual platform-supported commands. Candidate IOS commands may include `show access-lists`, `show ip nat translations`, `show ip nat statistics`, `show policy-map interface`, `show class-map`, `show ip dhcp snooping`, `show ip arp inspection`, `show port-security`, and automation logs/test output. Verify syntax against the selected image.

## 12. Evidence and Reporting

Store evidence under a predictable path, for example:

```text
lab/evidence/phase4/
├── security/
├── nat/
├── qos/
└── automation/
```

Capture:

- Before/after access tests for Guest, IoT, Corporate, and Management.
- ACL hit counters or firewall session/policy output.
- NAT translation/statistics before and after ISP failover.
- VPN/inter-site reachability while NAT is enabled.
- DSCP marking and QoS policy counters.
- Automation terminal output, unit-test results, sanitized logs, and generated backup filenames.

Redact usernames, passwords, PSKs, tokens, public-sensitive data, and any confidential information. Do not commit actual secrets or production credentials.

## 13. Acceptance Criteria / Definition of Done

Phase 4 is complete only when:

1. Design gate and policy matrices are documented, with unresolved assumptions explicitly listed.
2. Guest isolation and IoT least-privilege behavior are demonstrated with runtime evidence or clearly marked as blocked by unavailable lab dependencies.
3. NAT/PAT works for approved internal sources and ISP failover is verified where the topology supports it.
4. Inter-site VPN traffic remains functional after NAT policies are introduced.
5. Voice EF marking and WAN QoS policy counters are verified; video AF31 behavior is documented where applicable.
6. Automation securely loads inventory/credentials, provisions approved baseline/VLAN data, captures before/after state, creates timestamped backups, logs errors, and behaves idempotently.
7. Unit tests pass offline.
8. All static validators from Phases 0–4 pass without regressing earlier phases.
9. Runtime results distinguish `PASS`, `FAIL`, `BLOCKED`, and `NOT RUN – LAB REQUIRED` accurately.
10. Deployment, rollback, README, and evidence structure are complete.
11. No unapproved changes are made to Phase 0–3 source-of-truth artifacts.

## 14. Coding Agent Execution Prompt

Use the following prompt after placing this file in the repository (for example `docs/plan/TVI_Phase4_Security_QoS_Automation_Implementation_Spec.md`):

```text
Read the complete TVI_Phase4_Security_QoS_Automation_Implementation_Spec.md, the original assignment, and all existing Phase 0–3 design, configuration, validation, and test-result artifacts.

Implement Phase 4 only: Security & Hardening, NAT/PAT, QoS, and Network Automation.

First perform the mandatory Phase 2/3 design gate. Verify actual VLANs/subnets, interface roles, WAN/ISP paths, GRE/IPsec behavior, routing policy, device image capabilities, and runtime-test status. Do not assume prior static PASS means the lab works at runtime.

Then create the security, NAT, QoS, and automation design documents and policy matrices. Do not invent application ports, server addresses, NTP/Syslog/AAA server addresses, device features, or extra network prefixes. Mark unresolved details as NEEDS CONFIRMATION. Preserve existing approved addressing and Phase 0–3 configurations.

After the design is internally consistent, generate device-specific configuration add-ons and the automation implementation. Reuse the existing framework if one exists; otherwise use Python + Netmiko + PyYAML. Never commit plaintext credentials, PSKs, or tokens. Provide an offline unit-test suite with mocked device connections, dry-run mode, idempotency, pre/post backups, and sanitized logging.

Implement least-privilege policies: Guest internet-only; IoT only to documented services; Management reachable only from approved management sources; protect internal networks from unsolicited WAN access. Use exact approved prefixes and document ACL attachment points. Ensure NAT does not break GRE/IPsec site-to-site traffic. Reuse Phase 3 BGP ISP preference; do not invent a separate failover design.

For QoS, implement DSCP EF for voice and AF31 for video where required and supported. Apply appropriate bounded priority treatment on actual WAN egress interfaces. Explain any emulator limitation; do not claim production latency guarantees from policy counters alone.

Create all required Phase 4 documents, configuration/code files, static validators, tests, deployment/rollback instructions, and evidence directories. Run all existing validators and tests. Report exactly which checks were static, which unit tests ran, and which live EVE-NG/GNS3 tests remain pending. Do not mark unexecuted runtime tests as passed.

Do not overwrite unrelated files, do not change the source-of-truth IP plan silently, and do not start Phase 5 work. Commit only the Phase 4 deliverables after reviewing git diff and status. At completion, report the commit hash, changed files, validation output, runtime status, and blockers.
```

---

## 15. Important Notes for Human Review

Before approving Phase 4, the team should explicitly review:

1. Whether the current Phase 2 VLAN sizing is acceptable for broadcast-domain scale; security policy does not solve an oversized subnet by itself.
2. Whether the single centralized DHCP instance needs a documented availability design.
3. Whether the current Phase 3 IPsec PSK placeholder is substituted securely at deployment time. A literal placeholder is not a usable PSK and must never be pasted as-is into the router.
4. Whether Phase 3 OSPF passive-interface exceptions exist on every intended routed adjacency.
5. Whether ISP-A Local Preference is described only as local outbound path selection and not as a guarantee of inbound traffic engineering.
6. Whether HSRP active gateway and STP root assignments align for each service VLAN.
7. Whether ZTNA/SASE, commercial NGFW, EVPN-VXLAN, and WLC/CAPWAP are target-architecture items or live lab demonstrations, based on instructor-approved simulator/image scope.

**Final rule:** A repository containing configuration files is not equivalent to a functioning enterprise network. Runtime evidence from the actual emulated lab is required for any claim that connectivity, isolation, failover, NAT, QoS behavior, or device automation works end-to-end.
