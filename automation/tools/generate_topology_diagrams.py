#!/usr/bin/env python3
"""
generate_topology_diagrams.py
Generates publication-grade, 100% wired, accurately labeled Logical & Physical network diagrams:
- docs/02-network-design/logical-topology.svg + .png + .drawio
- docs/02-network-design/physical-topology.svg + .png + .drawio
"""

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DESIGN_DIR = REPO_ROOT / "docs" / "02-network-design"
EDGE_BIN = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
if not EDGE_BIN.exists():
    EDGE_BIN = Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")


LOGICAL_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 980" width="1600" height="980" font-family="Segoe UI, Calibri, Arial, sans-serif">
  <defs>
    <marker id="arr-red" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0,0 L8,4 L0,8 Z" fill="#c0392b"/>
    </marker>
    <marker id="arr-red-start" markerWidth="8" markerHeight="8" refX="1" refY="4" orient="auto">
      <path d="M8,0 L0,4 L8,8 Z" fill="#c0392b"/>
    </marker>
    <filter id="shadow" x="-3%" y="-3%" width="106%" height="108%">
      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect width="1600" height="980" fill="#ffffff"/>

  <!-- Title Banner -->
  <rect x="30" y="18" width="1540" height="58" rx="8" fill="#1e3a8a"/>
  <text x="800" y="44" text-anchor="middle" fill="#ffffff" font-size="20" font-weight="700">TECHVIET INNOVATIONS (TVI) — ENTERPRISE LOGICAL &amp; ROUTING ARCHITECTURE</text>
  <text x="800" y="65" text-anchor="middle" fill="#dbeafe" font-size="12.5">Dual-ISP eBGP Underlay  |  Dual-Cloud Full-Mesh GRE/IPsec Overlay (Tun12/13/23 + Bkp 112/113/123)  |  OSPFv2/v3 Area 0  |  Dual-Stack HSRPv2</text>

  <!-- Public WAN / ISP Cloud -->
  <rect x="390" y="92" width="820" height="122" rx="45" fill="#eff6ff" stroke="#3b82f6" stroke-width="2" stroke-dasharray="6,4" filter="url(#shadow)"/>
  <text x="800" y="114" text-anchor="middle" fill="#1d4ed8" font-size="13.5" font-weight="700">PUBLIC INTERNET &amp; DUAL-ISP TRANSIT UNDERLAY (DEMARCATION BOUNDARY)</text>

  <!-- IXP Link -->
  <line x1="650" y1="162" x2="950" y2="162" stroke="#2563eb" stroke-width="3"/>
  <rect x="725" y="149" width="150" height="24" rx="4" fill="#dbeafe" stroke="#60a5fa"/>
  <text x="800" y="165" text-anchor="middle" fill="#1e40af" font-size="11" font-weight="600">IXP eBGP: 10.255.100.0/30</text>

  <!-- ISP-A & ISP-B -->
  <g filter="url(#shadow)">
    <rect x="460" y="128" width="190" height="68" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="555" y="148" text-anchor="middle" fill="#14532d" font-size="13" font-weight="700">ISP-A-RTR01 (Primary)</text>
    <text x="555" y="165" text-anchor="middle" fill="#166534" font-size="11">AS 65101 | Lo0: 10.254.101.1</text>
    <text x="555" y="181" text-anchor="middle" fill="#15803d" font-size="10.5">DNS/Anycast: 8.8.8.8 | LocPrf 150</text>

    <rect x="950" y="128" width="190" height="68" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="1045" y="148" text-anchor="middle" fill="#14532d" font-size="13" font-weight="700">ISP-B-RTR01 (Backup)</text>
    <text x="1045" y="165" text-anchor="middle" fill="#166534" font-size="11">AS 65102 | Lo0: 10.254.102.1</text>
    <text x="1045" y="181" text-anchor="middle" fill="#15803d" font-size="10.5">DNS/Anycast: 1.1.1.1 | LocPrf 100</text>
  </g>

  <!-- Site Containers -->
  <!-- HCMC HQ -->
  <rect x="30" y="275" width="515" height="615" rx="10" fill="#f8fafc" stroke="#475569" stroke-width="2" filter="url(#shadow)"/>
  <rect x="30" y="275" width="515" height="44" rx="10" fill="#334155"/>
  <text x="287" y="295" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">HCMC HEADQUARTERS &amp; DATA CENTER (AS 65010)</text>
  <text x="287" y="312" text-anchor="middle" fill="#cbd5e1" font-size="11.5">Aggregate: 10.10.0.0/16  |  2001:db8:10::/48  |  Lo: 10.254.10.0/24</text>

  <!-- Hanoi R&D -->
  <rect x="575" y="275" width="465" height="615" rx="10" fill="#f8fafc" stroke="#475569" stroke-width="2" filter="url(#shadow)"/>
  <rect x="575" y="275" width="465" height="44" rx="10" fill="#334155"/>
  <text x="807" y="295" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">HANOI R&amp;D &amp; AI ENGINEERING CAMPUS (AS 65020)</text>
  <text x="807" y="312" text-anchor="middle" fill="#cbd5e1" font-size="11.5">Aggregate: 10.20.0.0/16  |  2001:db8:20::/48  |  Lo: 10.254.20.0/24</text>

  <!-- Da Nang Logistics -->
  <rect x="1070" y="275" width="500" height="615" rx="10" fill="#f8fafc" stroke="#475569" stroke-width="2" filter="url(#shadow)"/>
  <rect x="1070" y="275" width="500" height="44" rx="10" fill="#334155"/>
  <text x="1320" y="295" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">DA NANG LOGISTICS &amp; IOT HUB (AS 65030)</text>
  <text x="1320" y="312" text-anchor="middle" fill="#cbd5e1" font-size="11.5">Aggregate: 10.30.0.0/16  |  2001:db8:30::/48  |  Lo: 10.254.30.0/24</text>

  <!-- WAN Underlay Lines (Edge to ISPs) -->
  <!-- HCMC to ISP-A & ISP-B -->
  <line x1="250" y1="340" x2="500" y2="196" stroke="#16a34a" stroke-width="2.5"/>
  <line x1="325" y1="340" x2="980" y2="196" stroke="#ca8a04" stroke-width="2" stroke-dasharray="6,3"/>
  <!-- Hanoi to ISP-A & ISP-B -->
  <line x1="780" y1="340" x2="565" y2="196" stroke="#16a34a" stroke-width="2.5"/>
  <line x1="835" y1="340" x2="1035" y2="196" stroke="#ca8a04" stroke-width="2" stroke-dasharray="6,3"/>
  <!-- Da Nang to ISP-A & ISP-B -->
  <line x1="1290" y1="340" x2="620" y2="196" stroke="#16a34a" stroke-width="2.5"/>
  <line x1="1350" y1="340" x2="1095" y2="196" stroke="#ca8a04" stroke-width="2" stroke-dasharray="6,3"/>

  <!-- Full-Mesh GRE/IPsec Overlay Arcs (Tun12, Tun13, Tun23) -->
  <!-- Tun13 Arc across top of sites -->
  <path d="M 392 355 C 550 225, 1060 225, 1215 355" fill="none" stroke="#c0392b" stroke-width="2.8" stroke-dasharray="8,4" marker-start="url(#arr-red-start)" marker-end="url(#arr-red)"/>
  <rect x="695" y="236" width="225" height="22" rx="4" fill="#fef2f2" stroke="#f87171"/>
  <text x="807" y="251" text-anchor="middle" fill="#991b1b" font-size="10.5" font-weight="700">Tun13 / Bkp113: 10.253.13.0/30 (IPsec)</text>

  <!-- Tun12 HCMC <-> Hanoi -->
  <line x1="392" y1="382" x2="702" y2="382" stroke="#c0392b" stroke-width="2.8" stroke-dasharray="8,4" marker-start="url(#arr-red-start)" marker-end="url(#arr-red)"/>
  <rect x="448" y="369" width="198" height="22" rx="4" fill="#fef2f2" stroke="#f87171"/>
  <text x="547" y="384" text-anchor="middle" fill="#991b1b" font-size="10.5" font-weight="700">Tun12 / Bkp112: 10.253.12.0/30</text>

  <!-- Tun23 Hanoi <-> Da Nang -->
  <line x1="912" y1="382" x2="1215" y2="382" stroke="#c0392b" stroke-width="2.8" stroke-dasharray="8,4" marker-start="url(#arr-red-start)" marker-end="url(#arr-red)"/>
  <rect x="965" y="369" width="198" height="22" rx="4" fill="#fef2f2" stroke="#f87171"/>
  <text x="1064" y="384" text-anchor="middle" fill="#991b1b" font-size="10.5" font-weight="700">Tun23 / Bkp123: 10.253.23.0/30</text>

  <!-- ================= HCMC INTERNAL WIRING & NODES ================= -->
  <!-- Edge to Core1/Core2 -->
  <line x1="245" y1="415" x2="145" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <line x1="330" y1="415" x2="430" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <text x="165" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.10.0/30</text>
  <text x="372" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.10.4/30</text>

  <!-- Core1 <-> Core2 Po1 LACP -->
  <line x1="235" y1="512" x2="340" y2="512" stroke="#7c3aed" stroke-width="4"/>
  <line x1="235" y1="520" x2="340" y2="520" stroke="#7c3aed" stroke-width="4"/>
  <rect x="252" y="504" width="70" height="22" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
  <text x="287" y="519" text-anchor="middle" fill="#5b21b6" font-size="10.5" font-weight="700">Po1 LACP</text>

  <!-- Core1/2 to Access -->
  <line x1="125" y1="556" x2="125" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="395" y1="556" x2="165" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <text x="62" y="602" fill="#854d0e" font-size="10" font-weight="600">802.1Q Trunk</text>

  <!-- Core1/2 to DC Spine -->
  <line x1="175" y1="556" x2="405" y2="635" stroke="#0284c7" stroke-width="2.2"/>
  <line x1="435" y1="556" x2="435" y2="635" stroke="#0284c7" stroke-width="2.2"/>
  <text x="442" y="602" fill="#0369a1" font-size="10" font-weight="600">10.255.11.0 &amp; .4/30</text>

  <!-- DC Spine to DC Leaf -->
  <line x1="430" y1="705" x2="430" y2="755" stroke="#0284c7" stroke-width="2.5"/>
  <text x="438" y="736" fill="#0369a1" font-size="10" font-weight="600">10.255.12.0/30</text>

  <!-- Core1 Gi1/1 to HQ-SERVICES-SRV01 (VLAN 80) -->
  <path d="M 85 556 L 45 556 L 45 845 L 295 845" fill="none" stroke="#16a34a" stroke-width="2.2"/>
  <text x="155" y="839" text-anchor="middle" fill="#15803d" font-size="10" font-weight="700">Core1 Gi1/1 Access VLAN 80 (10.10.32.0/22)</text>

  <!-- Access to HCMC Users/Endpoints Zone -->
  <line x1="135" y1="705" x2="135" y2="755" stroke="#64748b" stroke-width="2"/>

  <!-- HCMC Nodes -->
  <g filter="url(#shadow)">
    <rect x="182" y="340" width="210" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="287" y="360" text-anchor="middle" fill="#9a3412" font-size="12.5" font-weight="700">HCMC-EDGE-RTR01</text>
    <text x="287" y="377" text-anchor="middle" fill="#7c2d12" font-size="10.5">Lo0: 10.254.10.1 | Dual-ISP NAT/PAT</text>
    <text x="287" y="393" text-anchor="middle" fill="#7c2d12" font-size="10.5">QoS LLQ (EF 20%) | IP SLA + EEM</text>
    <text x="287" y="407" text-anchor="middle" fill="#9a3412" font-size="10">OSPFv2/v3 Area 0 Default Originate</text>

    <rect x="55" y="480" width="180" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="145" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HCMC-CORE-SW01</text>
    <text x="145" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .2 Active: VL 10,40,60,80</text>
    <text x="145" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0 (-20)</text>
    <text x="145" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">ACL-GUEST-IN &amp; ACL-IOT-IN</text>

    <rect x="340" y="480" width="185" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="432" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HCMC-CORE-SW02</text>
    <text x="432" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .3 Active: VL 50,70,99</text>
    <text x="432" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0 (-20)</text>
    <text x="432" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">OSPFv2/v3 Peer on Vlan99</text>

    <rect x="55" y="635" width="175" height="70" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="142" y="655" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">HCMC-ACC-SW01</text>
    <text x="142" y="671" text-anchor="middle" fill="#854d0e" font-size="10.5">VLAN 10, 40, 50, 60, 70, 99</text>
    <text x="142" y="687" text-anchor="middle" fill="#854d0e" font-size="10">Snooping, DAI, PortSec, BPDUGrd</text>

    <rect x="335" y="635" width="190" height="70" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
    <text x="430" y="655" text-anchor="middle" fill="#0c4a6e" font-size="12" font-weight="700">HCMC-DC-SPINE01</text>
    <text x="430" y="671" text-anchor="middle" fill="#075985" font-size="10.5">Lo0: 10.254.10.4 | L3 ECMP Spine</text>
    <text x="430" y="687" text-anchor="middle" fill="#075985" font-size="10">OSPFv2/v3 Area 0 Fabric</text>

    <rect x="335" y="755" width="190" height="58" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
    <text x="430" y="775" text-anchor="middle" fill="#0c4a6e" font-size="12" font-weight="700">HCMC-DC-LEAF01</text>
    <text x="430" y="791" text-anchor="middle" fill="#075985" font-size="10.5">Lo0: 10.254.10.5 | Compute Leaf</text>
    <text x="430" y="805" text-anchor="middle" fill="#075985" font-size="9.5">(EVPN-VXLAN VTEP Target in Prod)</text>

    <rect x="55" y="755" width="185" height="62" rx="6" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>
    <text x="147" y="773" text-anchor="middle" fill="#1e293b" font-size="11" font-weight="700">HQ Trust Zones (2,000+ Users)</text>
    <text x="147" y="789" text-anchor="middle" fill="#334155" font-size="10">VL40 Corp /19 | VL10 Exec /24</text>
    <text x="147" y="804" text-anchor="middle" fill="#334155" font-size="10">VL50 Voice | VL60 Guest | VL70 IoT</text>

    <rect x="295" y="822" width="230" height="54" rx="7" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="410" y="841" text-anchor="middle" fill="#14532d" font-size="11.5" font-weight="700">HQ-SERVICES-SRV01 (VLAN 80)</text>
    <text x="410" y="857" text-anchor="middle" fill="#166534" font-size="10.5">Central DHCP: 10.10.32.10 | DNS/NTP: .11</text>
    <text x="410" y="870" text-anchor="middle" fill="#15803d" font-size="9.5">Default GW -&gt; 10.10.32.1 (HSRP VIP)</text>
  </g>

  <!-- ================= HANOI INTERNAL WIRING & NODES ================= -->
  <line x1="765" y1="415" x2="680" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <line x1="850" y1="415" x2="935" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <text x="682" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.20.0/30</text>
  <text x="892" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.20.4/30</text>

  <line x1="765" y1="512" x2="850" y2="512" stroke="#7c3aed" stroke-width="4"/>
  <line x1="765" y1="520" x2="850" y2="520" stroke="#7c3aed" stroke-width="4"/>
  <rect x="773" y="504" width="68" height="22" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
  <text x="807" y="519" text-anchor="middle" fill="#5b21b6" font-size="10.5" font-weight="700">Po1 LACP</text>

  <line x1="680" y1="556" x2="775" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="935" y1="556" x2="840" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="807" y1="705" x2="807" y2="760" stroke="#64748b" stroke-width="2"/>

  <g filter="url(#shadow)">
    <rect x="702" y="340" width="210" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="807" y="360" text-anchor="middle" fill="#9a3412" font-size="12.5" font-weight="700">HANOI-EDGE-RTR01</text>
    <text x="807" y="377" text-anchor="middle" fill="#7c2d12" font-size="10.5">Lo0: 10.254.20.1 | Direct SaaS PAT</text>
    <text x="807" y="393" text-anchor="middle" fill="#7c2d12" font-size="10.5">QoS LLQ (EF 20%) | IP SLA + EEM</text>
    <text x="807" y="407" text-anchor="middle" fill="#9a3412" font-size="10">Full-Mesh IPsec (Tun12, Tun23 + Bkp)</text>

    <rect x="595" y="480" width="170" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="680" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HANOI-CORE-SW01</text>
    <text x="680" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .2 Active: VL 20, 80</text>
    <text x="680" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0</text>
    <text x="680" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">DHCP Relay -&gt; 10.10.32.10</text>

    <rect x="850" y="480" width="170" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="935" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HANOI-CORE-SW02</text>
    <text x="935" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .3 Active: VL 50,60,70,99</text>
    <text x="935" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0</text>
    <text x="935" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">ACL-GUEST &amp; Local AI IoT ACL</text>

    <rect x="702" y="635" width="210" height="70" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="807" y="655" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">HANOI-ACC-SW01</text>
    <text x="807" y="671" text-anchor="middle" fill="#854d0e" font-size="10.5">VLAN 20, 50, 60, 70, 99 (802.1Q)</text>
    <text x="807" y="687" text-anchor="middle" fill="#854d0e" font-size="10">DHCP Snooping, DAI, Port Security</text>

    <rect x="645" y="760" width="325" height="92" rx="7" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>
    <text x="807" y="782" text-anchor="middle" fill="#1e293b" font-size="11.5" font-weight="700">Hanoi R&amp;D Subnets &amp; Trust Zones (1,500+ Engineers)</text>
    <text x="807" y="801" text-anchor="middle" fill="#334155" font-size="10.5">VL20 R&amp;D: 10.20.0.0/19 (8,190 hosts) | VL80 AI Cluster: 10.20.32.0/22</text>
    <text x="807" y="819" text-anchor="middle" fill="#334155" font-size="10.5">VL70 IoT Lab: 10.20.36.0/22 (MQTT -&gt; Local AI &amp; HQ DC only)</text>
    <text x="807" y="837" text-anchor="middle" fill="#334155" font-size="10.5">VL50 Voice: 10.20.40.0/23 | VL60 Guest: 10.20.42.0/23 | VL99 Mgmt</text>
  </g>

  <!-- ================= DA NANG INTERNAL WIRING & NODES ================= -->
  <line x1="1275" y1="415" x2="1180" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <line x1="1365" y1="415" x2="1460" y2="480" stroke="#0284c7" stroke-width="2.5"/>
  <text x="1180" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.30.0/30</text>
  <text x="1408" y="452" fill="#0369a1" font-size="10" font-weight="600">10.255.30.4/30</text>

  <line x1="1268" y1="512" x2="1372" y2="512" stroke="#7c3aed" stroke-width="4"/>
  <line x1="1268" y1="520" x2="1372" y2="520" stroke="#7c3aed" stroke-width="4"/>
  <rect x="1286" y="504" width="68" height="22" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
  <text x="1320" y="519" text-anchor="middle" fill="#5b21b6" font-size="10.5" font-weight="700">Po1 LACP</text>

  <line x1="1180" y1="556" x2="1285" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="1460" y1="556" x2="1355" y2="635" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="1320" y1="705" x2="1320" y2="760" stroke="#64748b" stroke-width="2"/>

  <g filter="url(#shadow)">
    <rect x="1215" y="340" width="210" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="1320" y="360" text-anchor="middle" fill="#9a3412" font-size="12.5" font-weight="700">DANANG-EDGE-RTR01</text>
    <text x="1320" y="377" text-anchor="middle" fill="#7c2d12" font-size="10.5">Lo0: 10.254.30.1 | Direct SaaS PAT</text>
    <text x="1320" y="393" text-anchor="middle" fill="#7c2d12" font-size="10.5">QoS LLQ (EF 20%) | IP SLA + EEM</text>
    <text x="1320" y="407" text-anchor="middle" fill="#9a3412" font-size="10">Full-Mesh IPsec (Tun13, Tun23 + Bkp)</text>

    <rect x="1092" y="480" width="176" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="1180" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">DANANG-CORE-SW01</text>
    <text x="1180" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .2 Active: VL 70 (16k IoT)</text>
    <text x="1180" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0</text>
    <text x="1180" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">DHCP Relay -&gt; 10.10.32.10</text>

    <rect x="1372" y="480" width="180" height="76" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="1462" y="500" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">DANANG-CORE-SW02</text>
    <text x="1462" y="516" text-anchor="middle" fill="#6b21a8" font-size="10.5">HSRP .3 Active: VL 30,50,60,80,99</text>
    <text x="1462" y="531" text-anchor="middle" fill="#6b21a8" font-size="10">STP Root Pri | Track Gi0/0</text>
    <text x="1462" y="546" text-anchor="middle" fill="#6b21a8" font-size="10">ACL-IOT -&gt; Local WMS + HQ DC</text>

    <rect x="1215" y="635" width="210" height="70" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="1320" y="655" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">DANANG-ACC-SW01</text>
    <text x="1320" y="671" text-anchor="middle" fill="#854d0e" font-size="10.5">VLAN 30, 50, 60, 70, 99 (802.1Q)</text>
    <text x="1320" y="687" text-anchor="middle" fill="#854d0e" font-size="10">DHCP Snooping, DAI, Port Security</text>

    <rect x="1142" y="760" width="356" height="92" rx="7" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>
    <text x="1320" y="782" text-anchor="middle" fill="#1e293b" font-size="11.5" font-weight="700">Da Nang Warehouse Zones (500+ Staff, 16,382 IoT)</text>
    <text x="1320" y="801" text-anchor="middle" fill="#334155" font-size="10.5">VL70 IoT Warehouse: 10.30.0.0/18 | VL30 Logistics: 10.30.64.0/20</text>
    <text x="1320" y="819" text-anchor="middle" fill="#334155" font-size="10.5">VL80 WMS Server: 10.30.80.0/22 (Local AGV/RFID Broker)</text>
    <text x="1320" y="837" text-anchor="middle" fill="#334155" font-size="10.5">VL50 Voice: 10.30.84.0/23 | VL60 Guest: 10.30.86.0/23 | VL99 Mgmt</text>
  </g>

  <!-- Legend Bar -->
  <rect x="30" y="908" width="1540" height="52" rx="8" fill="#f1f5f9" stroke="#cbd5e1"/>
  <line x1="55" y1="934" x2="105" y2="934" stroke="#16a34a" stroke-width="3"/>
  <text x="115" y="938" fill="#1e293b" font-size="11.5" font-weight="600">ISP-A Primary WAN (eBGP LocPrf 150)</text>

  <line x1="355" y1="934" x2="405" y2="934" stroke="#ca8a04" stroke-width="2.5" stroke-dasharray="6,3"/>
  <text x="415" y="938" fill="#1e293b" font-size="11.5" font-weight="600">ISP-B Backup WAN (eBGP LocPrf 100)</text>

  <line x1="650" y1="934" x2="700" y2="934" stroke="#c0392b" stroke-width="3" stroke-dasharray="8,4"/>
  <text x="710" y="938" fill="#1e293b" font-size="11.5" font-weight="600">Dual-Cloud GRE/IPsec Overlay (AES-256)</text>

  <line x1="975" y1="934" x2="1025" y2="934" stroke="#0284c7" stroke-width="3"/>
  <text x="1035" y="938" fill="#1e293b" font-size="11.5" font-weight="600">OSPFv2/OSPFv3 L3 P2P (/30 &amp; /127)</text>

  <line x1="1275" y1="931" x2="1320" y2="931" stroke="#7c3aed" stroke-width="3.5"/>
  <line x1="1275" y1="938" x2="1320" y2="938" stroke="#7c3aed" stroke-width="3.5"/>
  <text x="1330" y="938" fill="#1e293b" font-size="11.5" font-weight="600">802.3ad LACP Po1 / 802.1Q Trunk</text>
</svg>
"""


PHYSICAL_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 960" width="1600" height="960" font-family="Segoe UI, Calibri, Arial, sans-serif">
  <defs>
    <filter id="sh" x="-3%" y="-3%" width="106%" height="108%">
      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect width="1600" height="960" fill="#ffffff"/>

  <!-- Header -->
  <rect x="30" y="18" width="1540" height="56" rx="8" fill="#0f172a"/>
  <text x="800" y="43" text-anchor="middle" fill="#ffffff" font-size="20" font-weight="700">TECHVIET INNOVATIONS (TVI) — PHYSICAL WIRING &amp; GNS3 INTERFACE TOPOLOGY (20 NODES / 32 LINKS)</text>
  <text x="800" y="63" text-anchor="middle" fill="#94a3b8" font-size="12">100% Verified Cisco vIOS-L3 &amp; vIOS-L2 (Gi{1}/{0} 4x4 Slot/Port Mapping)  |  Console Ports 5000–5038</text>

  <!-- ISP Routers & IXP Link -->
  <line x1="660" y1="138" x2="940" y2="138" stroke="#2563eb" stroke-width="3"/>
  <text x="800" y="130" text-anchor="middle" fill="#1d4ed8" font-size="11" font-weight="700">Gi0/0 (.1) &lt;--- IXP 10.255.100.0/30 ---&gt; Gi0/0 (.2)</text>

  <g filter="url(#sh)">
    <rect x="440" y="96" width="220" height="84" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="550" y="117" text-anchor="middle" fill="#14532d" font-size="13" font-weight="700">ISP-A-RTR01 (Console :5000)</text>
    <text x="550" y="135" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/1: 10.255.1.2/30 (HCMC Gi0/1)</text>
    <text x="550" y="151" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/2: 10.255.2.2/30 (Hanoi Gi0/1)</text>
    <text x="550" y="167" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/3: 10.255.3.2/30 (DaNang Gi0/1)</text>

    <rect x="940" y="96" width="220" height="84" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="1050" y="117" text-anchor="middle" fill="#14532d" font-size="13" font-weight="700">ISP-B-RTR01 (Console :5002)</text>
    <text x="1050" y="135" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/1: 10.255.1.6/30 (HCMC Gi0/2)</text>
    <text x="1050" y="151" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/2: 10.255.2.6/30 (Hanoi Gi0/2)</text>
    <text x="1050" y="167" text-anchor="middle" fill="#166534" font-size="10.5">Gi0/3: 10.255.3.6/30 (DaNang Gi0/2)</text>
  </g>

  <!-- Site Frames -->
  <rect x="30" y="238" width="520" height="642" rx="10" fill="#f8fafc" stroke="#64748b" stroke-width="2"/>
  <rect x="30" y="238" width="520" height="36" rx="10" fill="#1e293b"/>
  <text x="290" y="261" text-anchor="middle" fill="#ffffff" font-size="13.5" font-weight="700">SITE 1: HCMC HQ &amp; DATA CENTER (9 Nodes)</text>

  <rect x="580" y="238" width="450" height="642" rx="10" fill="#f8fafc" stroke="#64748b" stroke-width="2"/>
  <rect x="580" y="238" width="450" height="36" rx="10" fill="#1e293b"/>
  <text x="805" y="261" text-anchor="middle" fill="#ffffff" font-size="13.5" font-weight="700">SITE 2: HANOI R&amp;D CAMPUS (5 Nodes)</text>

  <rect x="1060" y="238" width="510" height="642" rx="10" fill="#f8fafc" stroke="#64748b" stroke-width="2"/>
  <rect x="1060" y="238" width="510" height="36" rx="10" fill="#1e293b"/>
  <text x="1315" y="261" text-anchor="middle" fill="#ffffff" font-size="13.5" font-weight="700">SITE 3: DA NANG LOGISTICS HUB (5 Nodes)</text>

  <!-- Physical WAN Cables -->
  <line x1="255" y1="295" x2="490" y2="180" stroke="#16a34a" stroke-width="2.3"/>
  <line x1="325" y1="295" x2="985" y2="180" stroke="#ca8a04" stroke-width="2" stroke-dasharray="5,3"/>
  <line x1="780" y1="295" x2="550" y2="180" stroke="#16a34a" stroke-width="2.3"/>
  <line x1="835" y1="295" x2="1045" y2="180" stroke="#ca8a04" stroke-width="2" stroke-dasharray="5,3"/>
  <line x1="1285" y1="295" x2="615" y2="180" stroke="#16a34a" stroke-width="2.3"/>
  <line x1="1345" y1="295" x2="1115" y2="180" stroke="#ca8a04" stroke-width="2" stroke-dasharray="5,3"/>

  <!-- ================= HCMC PHYSICAL CABLES & BOXES ================= -->
  <line x1="240" y1="370" x2="145" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <line x1="340" y1="370" x2="435" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <text x="142" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/0 &lt;-&gt; Gi0/0</text>
  <text x="378" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/3 &lt;-&gt; Gi0/0</text>

  <!-- Po1 -->
  <line x1="235" y1="476" x2="345" y2="476" stroke="#7c3aed" stroke-width="3.5"/>
  <line x1="235" y1="484" x2="345" y2="484" stroke="#7c3aed" stroke-width="3.5"/>

  <!-- Core to Acc -->
  <line x1="120" y1="520" x2="120" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="395" y1="520" x2="170" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <text x="60" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/1</text>
  <text x="245" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/2</text>

  <!-- Core to Spine -->
  <line x1="185" y1="520" x2="405" y2="600" stroke="#0284c7" stroke-width="2.2"/>
  <line x1="445" y1="520" x2="445" y2="600" stroke="#0284c7" stroke-width="2.2"/>
  <text x="322" y="590" fill="#0369a1" font-size="10" font-weight="700">Gi1/0-&gt;Gi0/1</text>
  <text x="452" y="566" fill="#0369a1" font-size="10" font-weight="700">Gi1/0-&gt;Gi0/2</text>

  <!-- Spine to Leaf -->
  <line x1="435" y1="675" x2="435" y2="730" stroke="#0284c7" stroke-width="2.4"/>
  <text x="442" y="708" fill="#0369a1" font-size="10" font-weight="700">Gi0/0 &lt;-&gt; Gi0/0</text>

  <!-- Acc to HCMC-PC01 -->
  <line x1="142" y1="675" x2="142" y2="730" stroke="#16a34a" stroke-width="2.2"/>
  <text x="150" y="708" fill="#15803d" font-size="10" font-weight="700">Gi0/3 &lt;-&gt; e0</text>

  <!-- Core1 Gi1/1 to HQ-SERVICES-SRV01 Gi0/0 -->
  <path d="M 80 520 L 44 520 L 44 835 L 285 835" fill="none" stroke="#16a34a" stroke-width="2.4"/>
  <text x="162" y="828" text-anchor="middle" fill="#15803d" font-size="10" font-weight="700">Core1 Gi1/1 &lt;-&gt; SRV01 Gi0/0 (VLAN 80)</text>

  <g filter="url(#sh)">
    <rect x="180" y="295" width="220" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="290" y="314" text-anchor="middle" fill="#9a3412" font-size="12" font-weight="700">HCMC-EDGE-RTR01 (:5004)</text>
    <text x="290" y="330" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/1-&gt;ISP-A(.1) | Gi0/2-&gt;ISP-B(.5)</text>
    <text x="290" y="345" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/0-&gt;Core1(.2) | Gi0/3-&gt;Core2(.6)</text>
    <text x="290" y="360" text-anchor="middle" fill="#9a3412" font-size="10">vIOS-L3 512MB | Tun12,13,112,113</text>

    <rect x="55" y="440" width="180" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="145" y="459" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HCMC-CORE-SW01 (:5006)</text>
    <text x="145" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge | Gi0/1-2: Po1</text>
    <text x="145" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/3: Acc1 | Gi1/0: DC Spine</text>
    <text x="145" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">Gi1/1: SRV01 | vIOS-L2 1024MB</text>

    <rect x="345" y="440" width="185" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="437" y="459" text-anchor="middle" fill="#581c87" font-size="12" font-weight="700">HCMC-CORE-SW02 (:5008)</text>
    <text x="437" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge | Gi0/1-2: Po1</text>
    <text x="437" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/3: Acc1 | Gi1/0: DC Spine</text>
    <text x="437" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">Unused-&gt;VL999 | vIOS-L2 1024MB</text>

    <rect x="55" y="600" width="180" height="75" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="145" y="619" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">HCMC-ACC-SW01 (:5010)</text>
    <text x="145" y="635" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/1-2: Trunks to Core1/2</text>
    <text x="145" y="650" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/3: VL40 | Gi1/0: VL10</text>
    <text x="145" y="665" text-anchor="middle" fill="#854d0e" font-size="10">Gi1/1: VL70 | Gi1/2: VL60 AP</text>

    <rect x="340" y="600" width="190" height="75" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
    <text x="435" y="619" text-anchor="middle" fill="#0c4a6e" font-size="12" font-weight="700">HCMC-DC-SPINE01 (:5012)</text>
    <text x="435" y="635" text-anchor="middle" fill="#075985" font-size="10">Gi0/1: Core1 (10.255.11.2/30)</text>
    <text x="435" y="650" text-anchor="middle" fill="#075985" font-size="10">Gi0/2: Core2 (10.255.11.6/30)</text>
    <text x="435" y="665" text-anchor="middle" fill="#075985" font-size="10">Gi0/0: Leaf1 (10.255.12.1/30)</text>

    <rect x="340" y="730" width="190" height="60" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
    <text x="435" y="750" text-anchor="middle" fill="#0c4a6e" font-size="12" font-weight="700">HCMC-DC-LEAF01 (:5014)</text>
    <text x="435" y="766" text-anchor="middle" fill="#075985" font-size="10">Gi0/0: Spine1 (10.255.12.2/30)</text>
    <text x="435" y="781" text-anchor="middle" fill="#075985" font-size="10">Lo0: 10.254.10.5 | vIOS-L2 1024MB</text>

    <rect x="65" y="730" width="160" height="56" rx="7" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
    <text x="145" y="750" text-anchor="middle" fill="#14532d" font-size="11.5" font-weight="700">HCMC-PC01 (:5034)</text>
    <text x="145" y="766" text-anchor="middle" fill="#166534" font-size="10">VPCS e0 | VLAN 40 DHCP</text>
    <text x="145" y="780" text-anchor="middle" fill="#166534" font-size="9.5">GW: 10.10.0.1</text>

    <rect x="285" y="808" width="245" height="58" rx="7" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
    <text x="407" y="827" text-anchor="middle" fill="#14532d" font-size="11.5" font-weight="700">HQ-SERVICES-SRV01 (:5016)</text>
    <text x="407" y="843" text-anchor="middle" fill="#166534" font-size="10">vIOS-L3 512MB | Gi0/0: 10.10.32.10 &amp; .11</text>
    <text x="407" y="858" text-anchor="middle" fill="#166534" font-size="10">13 VLSM DHCP Pools + DNS + NTP Master</text>
  </g>

  <!-- ================= HANOI PHYSICAL CABLES & BOXES ================= -->
  <line x1="765" y1="370" x2="675" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <line x1="845" y1="370" x2="935" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <text x="672" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/0 &lt;-&gt; Gi0/0</text>
  <text x="880" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/3 &lt;-&gt; Gi0/0</text>

  <line x1="760" y1="476" x2="850" y2="476" stroke="#7c3aed" stroke-width="3.5"/>
  <line x1="760" y1="484" x2="850" y2="484" stroke="#7c3aed" stroke-width="3.5"/>

  <line x1="675" y1="520" x2="775" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="935" y1="520" x2="835" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <text x="682" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/1</text>
  <text x="875" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/2</text>

  <line x1="805" y1="675" x2="805" y2="740" stroke="#16a34a" stroke-width="2.2"/>
  <text x="813" y="712" fill="#15803d" font-size="10" font-weight="700">Gi0/3 &lt;-&gt; e0</text>

  <g filter="url(#sh)">
    <rect x="695" y="295" width="220" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="805" y="314" text-anchor="middle" fill="#9a3412" font-size="12" font-weight="700">HANOI-EDGE-RTR01 (:5018)</text>
    <text x="805" y="330" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/1-&gt;ISP-A(.1) | Gi0/2-&gt;ISP-B(.5)</text>
    <text x="805" y="345" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/0-&gt;Core1(.2) | Gi0/3-&gt;Core2(.6)</text>
    <text x="805" y="360" text-anchor="middle" fill="#9a3412" font-size="10">vIOS-L3 512MB | Tun12,23,112,123</text>

    <rect x="595" y="440" width="165" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="677" y="459" text-anchor="middle" fill="#581c87" font-size="11.5" font-weight="700">HANOI-CORE-SW01 (:5020)</text>
    <text x="677" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge (10.255.20.1)</text>
    <text x="677" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/1-2: Po1 | Gi0/3: Acc1</text>
    <text x="677" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">vIOS-L2 1024MB</text>

    <rect x="850" y="440" width="165" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="932" y="459" text-anchor="middle" fill="#581c87" font-size="11.5" font-weight="700">HANOI-CORE-SW02 (:5022)</text>
    <text x="932" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge (10.255.20.5)</text>
    <text x="932" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/1-2: Po1 | Gi0/3: Acc1</text>
    <text x="932" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">vIOS-L2 1024MB</text>

    <rect x="705" y="600" width="200" height="75" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="805" y="619" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">HANOI-ACC-SW01 (:5024)</text>
    <text x="805" y="635" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/1-2: Trunks to Core1/2</text>
    <text x="805" y="650" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/3: VL20 R&amp;D | Gi1/0: VL70</text>
    <text x="805" y="665" text-anchor="middle" fill="#854d0e" font-size="10">Gi1/1: VL60 AP | Unused-&gt;VL999</text>

    <rect x="715" y="740" width="180" height="60" rx="7" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
    <text x="805" y="760" text-anchor="middle" fill="#14532d" font-size="11.5" font-weight="700">HANOI-PC01 (:5036)</text>
    <text x="805" y="776" text-anchor="middle" fill="#166534" font-size="10">VPCS e0 | VLAN 20 DHCP Relay</text>
    <text x="805" y="791" text-anchor="middle" fill="#166534" font-size="9.5">GW: 10.20.0.1 -&gt; HQ 10.10.32.10</text>
  </g>

  <!-- ================= DA NANG PHYSICAL CABLES & BOXES ================= -->
  <line x1="1275" y1="370" x2="1175" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <line x1="1355" y1="370" x2="1455" y2="440" stroke="#0284c7" stroke-width="2.4"/>
  <text x="1170" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/0 &lt;-&gt; Gi0/0</text>
  <text x="1395" y="410" fill="#0369a1" font-size="10" font-weight="700">Gi0/3 &lt;-&gt; Gi0/0</text>

  <line x1="1265" y1="476" x2="1365" y2="476" stroke="#7c3aed" stroke-width="3.5"/>
  <line x1="1265" y1="484" x2="1365" y2="484" stroke="#7c3aed" stroke-width="3.5"/>

  <line x1="1175" y1="520" x2="1285" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <line x1="1455" y1="520" x2="1345" y2="600" stroke="#ca8a04" stroke-width="2.2"/>
  <text x="1182" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/1</text>
  <text x="1388" y="566" fill="#854d0e" font-size="10" font-weight="700">Gi0/3-&gt;Gi0/2</text>

  <line x1="1315" y1="675" x2="1315" y2="740" stroke="#16a34a" stroke-width="2.2"/>
  <text x="1323" y="712" fill="#15803d" font-size="10" font-weight="700">Gi1/0 &lt;-&gt; e0</text>

  <g filter="url(#sh)">
    <rect x="1205" y="295" width="220" height="75" rx="7" fill="#ffedd5" stroke="#ea580c" stroke-width="2"/>
    <text x="1315" y="314" text-anchor="middle" fill="#9a3412" font-size="12" font-weight="700">DANANG-EDGE-RTR01 (:5026)</text>
    <text x="1315" y="330" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/1-&gt;ISP-A(.1) | Gi0/2-&gt;ISP-B(.5)</text>
    <text x="1315" y="345" text-anchor="middle" fill="#7c2d12" font-size="10">Gi0/0-&gt;Core1(.2) | Gi0/3-&gt;Core2(.6)</text>
    <text x="1315" y="360" text-anchor="middle" fill="#9a3412" font-size="10">vIOS-L3 512MB | Tun13,23,113,123</text>

    <rect x="1085" y="440" width="180" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="1175" y="459" text-anchor="middle" fill="#581c87" font-size="11.5" font-weight="700">DANANG-CORE-SW01 (:5028)</text>
    <text x="1175" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge (10.255.30.1)</text>
    <text x="1175" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/1-2: Po1 | Gi0/3: Acc1</text>
    <text x="1175" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">vIOS-L2 1024MB</text>

    <rect x="1365" y="440" width="185" height="80" rx="7" fill="#f3e8ff" stroke="#9333ea" stroke-width="2"/>
    <text x="1457" y="459" text-anchor="middle" fill="#581c87" font-size="11.5" font-weight="700">DANANG-CORE-SW02 (:5030)</text>
    <text x="1457" y="475" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/0: Edge (10.255.30.5)</text>
    <text x="1457" y="490" text-anchor="middle" fill="#6b21a8" font-size="10">Gi0/1-2: Po1 | Gi0/3: Acc1</text>
    <text x="1457" y="505" text-anchor="middle" fill="#6b21a8" font-size="10">vIOS-L2 1024MB</text>

    <rect x="1210" y="600" width="210" height="75" rx="7" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
    <text x="1315" y="619" text-anchor="middle" fill="#713f12" font-size="12" font-weight="700">DANANG-ACC-SW01 (:5032)</text>
    <text x="1315" y="635" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/1-2: Trunks to Core1/2</text>
    <text x="1315" y="650" text-anchor="middle" fill="#854d0e" font-size="10">Gi0/3: VL30 | Gi1/0-1: VL70 IoT</text>
    <text x="1315" y="665" text-anchor="middle" fill="#854d0e" font-size="10">Gi1/2: VL60 AP | Unused-&gt;VL999</text>

    <rect x="1220" y="740" width="190" height="60" rx="7" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
    <text x="1315" y="760" text-anchor="middle" fill="#14532d" font-size="11.5" font-weight="700">DANANG-IOT01 (:5038)</text>
    <text x="1315" y="776" text-anchor="middle" fill="#166534" font-size="10">VPCS e0 | VLAN 70 DHCP Relay</text>
    <text x="1315" y="791" text-anchor="middle" fill="#166534" font-size="9.5">GW: 10.30.0.1 -&gt; WMS/HQ DC</text>

    <!-- Po1 Foreground Pills -->
    <rect x="247" y="469" width="86" height="20" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
    <text x="290" y="483" text-anchor="middle" fill="#5b21b6" font-size="9.5" font-weight="700">Po1: Gi0/1-2</text>
    <rect x="762" y="469" width="86" height="20" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
    <text x="805" y="483" text-anchor="middle" fill="#5b21b6" font-size="9.5" font-weight="700">Po1: Gi0/1-2</text>
    <rect x="1272" y="469" width="86" height="20" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
    <text x="1315" y="483" text-anchor="middle" fill="#5b21b6" font-size="9.5" font-weight="700">Po1: Gi0/1-2</text>
  </g>

  <!-- Footer Note -->
  <rect x="30" y="896" width="1540" height="44" rx="8" fill="#f1f5f9" stroke="#cbd5e1"/>
  <text x="800" y="923" text-anchor="middle" fill="#334155" font-size="11.5" font-weight="600">vIOS-L2 Hardware Slot Matrix: Slot 0 = Gi0/0..3 (adp 0..3)  |  Slot 1 = Gi1/0..3 (adp 4..7)  |  Slot 2 = Gi2/0..3 (adp 8..11)  |  Slot 3 = Gi3/0..3 (adp 12..15) — All Unused Ports Shutdown in VLAN 999</text>
</svg>
"""


def wrap_drawio(diagram_id, diagram_name, svg_content, w, h):
    """Embeds crisp lossless vector topology inside a valid Draw.io mxfile container."""
    import base64
    b64 = base64.b64encode(svg_content.encode("utf-8")).decode("ascii")
    return f"""<mxfile host="app.diagrams.net" modified="2026-11-29T20:35:00.000Z" version="24.0.0" type="device">
  <diagram id="{diagram_id}" name="{diagram_name}">
    <mxGraphModel dx="{w}" dy="{h}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{w}" pageHeight="{h}" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="2" value="" style="shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=1;aspect=fixed;image=data:image/svg+xml,{b64};" vertex="1" parent="1">
          <mxGeometry x="0" y="0" width="{w}" height="{h}" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""


def render_svg_to_png(svg_path: Path, png_path: Path, width: int, height: int):
    if not EDGE_BIN.exists():
        print(f"[WARN] Edge not found; skipping PNG render for {svg_path.name}")
        return
    html_wrapper = svg_path.parent / f"_tmp_{svg_path.stem}.html"
    svg_txt = svg_path.read_text(encoding="utf-8")
    html_wrapper.write_text(
        f"<!doctype html><html><head><meta charset='utf-8'><style>*{{margin:0;padding:0;overflow:hidden;background:#fff;}}</style></head><body>{svg_txt}</body></html>",
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [
                str(EDGE_BIN),
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-extensions",
                f"--window-size={width},{height}",
                f"--screenshot={png_path}",
                html_wrapper.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=15,
        )
        print(f"[OK] Rendered high-res PNG: {png_path}")
    finally:
        html_wrapper.unlink(missing_ok=True)


def main():
    DESIGN_DIR.mkdir(parents=True, exist_ok=True)

    log_svg = DESIGN_DIR / "logical-topology.svg"
    phy_svg = DESIGN_DIR / "physical-topology.svg"
    log_svg.write_text(LOGICAL_SVG.strip(), encoding="utf-8")
    phy_svg.write_text(PHYSICAL_SVG.strip(), encoding="utf-8")

    (DESIGN_DIR / "logical-topology.drawio").write_text(
        wrap_drawio("TVI-Logical-Topology", "TVI Logical Topology", LOGICAL_SVG.strip(), 1600, 980),
        encoding="utf-8",
    )
    (DESIGN_DIR / "physical-topology.drawio").write_text(
        wrap_drawio("TVI-Physical-Topology", "TVI Physical Topology", PHYSICAL_SVG.strip(), 1600, 960),
        encoding="utf-8",
    )

    render_svg_to_png(log_svg, DESIGN_DIR / "logical-topology.png", 1600, 980)
    render_svg_to_png(phy_svg, DESIGN_DIR / "physical-topology.png", 1600, 960)
    print("[OK] Topology diagrams (.svg, .png, .drawio) updated.")


if __name__ == "__main__":
    main()
