# TVI – Network Design & Implementation Brief for Coding Agent

> **Mục đích:** Tài liệu này chuyển Assignment 2 – *Advanced Enterprise Network Design & Implementation* thành một kế hoạch thiết kế và triển khai có thể giao cho coding agent. Agent cần đọc tài liệu này cùng đề gốc, kiểm tra repository hiện tại trước khi sửa, sau đó tạo sơ đồ, bảng địa chỉ, cấu hình, automation và tài liệu kiểm thử.
>
> **Quy ước:**
> - **[ĐỀ BÀI]**: yêu cầu được nêu trực tiếp trong Assignment.
> - **[ĐỀ XUẤT]**: quyết định kiến trúc/IP do nhóm đề xuất để biến yêu cầu thành thiết kế cụ thể; cần cho phép chỉnh sửa.
> - **[CẦN XÁC NHẬN]**: nội dung mâu thuẫn, thiếu dữ liệu hoặc phụ thuộc image/phần cứng/ý kiến giảng viên.

---

## 1. Vai trò và ranh giới công việc

### 1.1. Những việc ChatGPT có thể chuẩn bị

ChatGPT có thể hỗ trợ tạo và rà soát các tài liệu/sản phẩm sau:

1. Phân tích yêu cầu và lập ma trận đối chiếu yêu cầu – thiết kế – kiểm thử.
2. Đề xuất logical topology, physical topology và cách phân chia thiết bị theo ba site.
3. Lập IP plan IPv4 VLSM, IPv6 hierarchical addressing, VLAN/subnet/gateway/relay.
4. Đề xuất kiến trúc OSPF, BGP, IPsec, EVPN-VXLAN, redundancy, security và QoS.
5. Soạn cấu hình mẫu theo đúng hệ điều hành thiết bị đã chọn.
6. Viết Python Netmiko/NAPALM hoặc Ansible để provision, backup và logging.
7. Soạn test plan, lệnh xác minh, checklist demo và khung Technical Explanation Report.
8. Đọc output/screenshot/log do người dùng hoặc agent cung cấp để tìm lỗi và đề xuất cách sửa.

### 1.2. Những việc phải thực hiện trong môi trường lab

ChatGPT không thể tự truy cập EVE-NG/GNS3 đang chạy trên máy cá nhân, tự bật node, kết nối console/SSH vào lab riêng hoặc xác nhận failover thực tế nếu không có dữ liệu kiểm thử được cung cấp.

Các việc sau phải được agent/người dùng thực hiện trong EVE-NG/GNS3/CML:

- Import và kiểm tra image thiết bị.
- Khởi tạo topology, nối dây và bật node.
- Chạy cấu hình trên thiết bị ảo.
- Kiểm tra khả năng tương thích CLI/protocol theo image.
- Chạy ping/traceroute/show commands, ngắt link để kiểm tra failover.
- Chụp ảnh và lưu output làm bằng chứng.
- Thực hiện live demo 15 phút.

**Nguyên tắc:** Không được ghi trong báo cáo rằng tính năng đã hoạt động nếu chưa có output/screenshot kiểm chứng từ lab.

---

## 2. Tóm tắt yêu cầu đề bài

### 2.1. Bối cảnh doanh nghiệp

TVI có ba site chính:

| Site | Địa điểm | Quy mô ban đầu | Đặc điểm |
|---|---|---:|---|
| HQ | TP. Hồ Chí Minh | 2.000+ users | Data Center, Executive Offices, dịch vụ tập trung |
| R&D | Hà Nội | 1.500+ users | AI labs, high-bandwidth compute, private cloud |
| Logistics | Đà Nẵng | 500+ users | IoT tracking, warehouse automation, Wi-Fi |

Quy mô toàn hệ thống: 4.000+ internal users, 10.000+ IoT endpoints, guest network; thiết kế có khả năng mở rộng lên 10.000+ users vào năm 2030.

### 2.2. Các mục tiêu chính

- High availability và redundancy ở Layer 2/Layer 3; tránh single point of failure trong thiết kế mục tiêu.
- SD-WAN/WAN kết nối HCMC, Hanoi, Da Nang; dual ISP broadband và MPLS underlay theo đề.
- Local Internet/cloud breakout tại branch, tránh backhaul toàn bộ SaaS traffic qua HQ.
- Data Center Spine-and-Leaf sử dụng EVPN-VXLAN.
- Campus LAN dùng collapsed-core hoặc three-tier; VLAN động và loop prevention.
- Phân đoạn Corporate, Guest, IoT; NGFW/ACL/micro-segmentation.
- IPv4/IPv6 dual-stack; IPv4 VLSM.
- OSPF cho internal site routing/underlay; BGP cho inter-site và external ISP routing/overlay theo yêu cầu đề.
- HSRP/VRRP cho default gateway; LACP EtherChannel cho core links.
- DHCP server tập trung tại HQ và DHCP Relay tại branches.
- QoS ưu tiên VoIP trên WAN.
- Python Netmiko/NAPALM hoặc Ansible cho automation.
- WLC/CAPWAP cho wireless.

### 2.3. Các công nghệ cần thể hiện

| Nhóm | Công nghệ |
|---|---|
| Routing/Switching | OSPFv3, MP-BGP, EVPN-VXLAN, IPv4/IPv6 Dual-Stack |
| WAN | SD-WAN concepts, IPsec VPN, NAT/PAT |
| Security | Port Security, DHCP Snooping, DAI, Zone-based Firewall, ZTNA principles |
| Automation | Python (Netmiko/NAPALM) hoặc Ansible |
| Wireless | WLC + CAPWAP |
| HA | HSRP/VRRP, LACP, STP/RSTP/MSTP |

---

## 3. Kiến trúc đề xuất

> Đây là **kiến trúc đề xuất**, không phải sơ đồ vật lý duy nhất bắt buộc. Agent cần tạo sơ đồ rõ ràng và không tự ý khẳng định các tính năng đã triển khai nếu lab image không hỗ trợ.

### 3.1. Phân lớp kiến trúc

1. **Campus LAN tại từng site:** Access/Distribution/Core hoặc Collapsed Core; phân VLAN; RSTP/MSTP; LACP; HSRP/VRRP.
2. **HQ Data Center:** Spine-and-Leaf; Leaf làm VTEP; EVPN control plane qua MP-BGP; VXLAN overlay; routed Layer 3 underlay.
3. **WAN:** Mỗi site có WAN edge; dùng hai ISP/underlay path trong thiết kế mục tiêu; site-to-site IPsec overlay; BGP trao đổi route inter-site và eBGP với ISP.
4. **Internet/SaaS:** Local breakout tại từng branch; NAT/PAT ở edge; không ép toàn bộ Internet traffic đi qua HQ.
5. **Security zones:** Corporate, Guest, IoT, Server/Data Center, Voice, Management và WAN/Internet.
6. **Automation:** Một Linux automation/control node trong VLAN/segment Management, chỉ được SSH đến thiết bị quản trị theo ACL.

### 3.2. Luồng kết nối logic

```text
                         +-------------------+
                         |     ISP / Cloud   |
                         |   ISP-A  ISP-B    |
                         +----+---------+----+
                              |         |
                 +------------+---------+------------+
                 |            SD-WAN / WAN            |
                 |   eBGP + IPsec overlay + QoS       |
                 +-------+-------------------+--------+
                         |                   |
                  +------+-----+       +-----+------+
                  | HCMC HQ    |       | Hanoi R&D  |
                  | Campus LAN |       | Campus LAN |
                  | Data Center|       | AI/Compute |
                  +------+-----+       +------------+
                         |
                  +------+------+
                  | Da Nang     |
                  | Logistics   |
                  | IoT/Warehouse|
                  +-------------+
```

Sơ đồ trên chỉ mô tả quan hệ logic; sơ đồ kỹ thuật cuối cùng phải thể hiện thiết bị, interface ID, subnet, VLAN, ISP links, IPsec tunnel, routing adjacency, security zone và điểm demarcation.

### 3.3. Underlay và overlay – quy tắc thiết kế

- **Underlay nội bộ site:** OSPF cho reachability giữa các router/L3 switches và loopback trong cùng site.
- **IPv6:** Dùng OSPFv3 nếu image hỗ trợ; đối với IPv4, dùng OSPFv2 hoặc address-family phù hợp với NOS. Không được mặc định mọi image có cùng cú pháp.
- **WAN edge:** eBGP với ISP; IPsec tunnel là đường overlay giữa các site.
- **Inter-site routing:** BGP chạy qua tunnel/overlay để trao đổi các prefix của HQ, Hanoi, Da Nang. Có thể chọn eBGP theo site ASN hoặc iBGP trong enterprise AS; phải mô tả rõ lựa chọn trong báo cáo.
- **Data Center EVPN:** MP-BGP EVPN là control plane cho VXLAN; đây là chức năng riêng của DC fabric, không nhầm với việc chỉ chạy BGP giữa ba site.
- **Route filtering:** Chỉ quảng bá các prefix được phép; không quảng bá management/guest hoặc default route một cách tùy tiện.

### 3.4. ASN đề xuất cho lab

Các ASN dưới đây dùng private ASN để mô phỏng, có thể điều chỉnh khi chốt topology:

| Thành phần | ASN đề xuất |
|---|---:|
| TVI HQ | 65010 |
| TVI Hanoi | 65020 |
| TVI Da Nang | 65030 |
| ISP-A | 65101 |
| ISP-B | 65102 |

Nếu agent chọn mô hình một enterprise AS chung và iBGP giữa site edges, phải cập nhật lại bảng ASN và giải thích route-reflector/neighbor design. Không triển khai đồng thời hai mô hình ASN khác nhau.

### 3.5. Redundancy

Thiết kế mục tiêu nên có:

- Hai thiết bị L3/core hoặc cặp distribution L3 có HSRP/VRRP.
- Hai đường uplink/ISP path tại mỗi site nếu tài nguyên lab cho phép.
- LACP EtherChannel giữa cùng một cặp thiết bị hỗ trợ LACP.
- STP root primary/secondary có chủ đích.
- Hai đường đi hợp lệ đến các dịch vụ quan trọng; kiểm tra failover.

**Lưu ý về EtherChannel:** Không cấu hình một port-channel qua hai switch độc lập nếu không có StackWise/VSS/vPC/MLAG hoặc công nghệ multi-chassis tương ứng. Trong lab đơn giản, EtherChannel phải nối giữa cùng một cặp switch.

**Lưu ý về 99.99% uptime:** Một lab mô phỏng ngắn không thể chứng minh SLA 99.99% trong thực tế. Báo cáo cần trình bày đây là mục tiêu thiết kế và chứng minh các cơ chế dự phòng/failover đã mô phỏng, không tuyên bố đã đo được uptime bốn số 9.

---

## 4. IP Addressing Plan đề xuất

> **Cảnh báo:** Đề bài không cung cấp số lượng thiết bị chính xác theo từng VLAN/phòng ban. Bảng dưới đây là phương án khởi đầu để agent có thể dựng lab và tạo cấu hình nhất quán. Nhóm có thể điều chỉnh sau khi thống nhất phân bổ người dùng. Tất cả địa chỉ đều là địa chỉ private/documentation dùng trong lab, không phải địa chỉ public để triển khai Internet thực tế.

### 4.1. Quy hoạch tổng thể

| Site | IPv4 site block | IPv6 documentation prefix |
|---|---|---|
| HCMC HQ | `10.10.0.0/16` | `2001:db8:10::/48` |
| Hanoi R&D | `10.20.0.0/16` | `2001:db8:20::/48` |
| Da Nang Logistics | `10.30.0.0/16` | `2001:db8:30::/48` |
| WAN/transit | `10.255.0.0/16` | `2001:db8:ffff::/48` |
| Loopbacks | `10.254.0.0/16` | `2001:db8:fffe::/48` |
| IPsec tunnel addressing (nếu cần địa chỉ tunnel riêng) | `10.253.0.0/16` | `2001:db8:fffd::/48` |

### 4.2. VLAN convention

| VLAN ID | Tên chuẩn | Vai trò |
|---:|---|---|
| 10 | `EXEC_FINANCE` | Executive/Finance |
| 20 | `RND_ENGINEERING` | R&D/Engineering |
| 30 | `LOGISTICS_OPS` | Logistics operations |
| 40 | `CORP_USERS` | Người dùng nội bộ chung – VLAN bổ sung đề xuất |
| 50 | `VOICE` | VoIP – VLAN bổ sung đề xuất |
| 60 | `GUEST` | Khách – VLAN bổ sung đề xuất |
| 70 | `IOT` | IoT/warehouse – VLAN bổ sung đề xuất |
| 80 | `SERVER_DC` | Server/Data Center – VLAN bổ sung đề xuất |
| 99 | `MANAGEMENT` | Quản trị thiết bị mạng |
| 999 | `BLACKHOLE` | Cổng không sử dụng; shutdown và không cấp cho user |

VLAN 10/20/30/99 có trong phần Automation starter code của đề. VLAN 40/50/60/70/80/999 là phần mở rộng đề xuất để thể hiện rõ corporate users, voice, guest, IoT, server và hardening.

Không bắt buộc tạo tất cả VLAN tại cả ba site. Chỉ tạo VLAN phù hợp với chức năng site; cùng VLAN ID ở nhiều site không có nghĩa là phải kéo dài Layer 2 giữa các thành phố.

### 4.3. Subnet IPv4 đề xuất

| Site | VLAN | Subnet | Usable hosts (xấp xỉ) | Gateway ảo đề xuất | Ghi chú |
|---|---:|---|---:|---|---|
| HCMC | 40 | `10.10.0.0/19` | 8,190 | `10.10.0.1` | Corporate users; đủ dư địa tăng trưởng |
| HCMC | 10 | `10.10.48.0/24` | 254 | `10.10.48.1` | Executive/Finance |
| HCMC | 80 | `10.10.32.0/22` | 1,022 | `10.10.32.1` | Data Center servers/services |
| HCMC | 70 | `10.10.36.0/22` | 1,022 | `10.10.36.1` | IoT nội bộ HQ (ước tính) |
| HCMC | 50 | `10.10.40.0/23` | 510 | `10.10.40.1` | Voice |
| HCMC | 60 | `10.10.42.0/23` | 510 | `10.10.42.1` | Guest |
| HCMC | 99 | `10.10.44.0/24` | 254 | `10.10.44.1` | Management |
| Hanoi | 20 | `10.20.0.0/19` | 8,190 | `10.20.0.1` | R&D/Engineering users |
| Hanoi | 80 | `10.20.32.0/22` | 1,022 | `10.20.32.1` | AI compute/private services |
| Hanoi | 70 | `10.20.36.0/22` | 1,022 | `10.20.36.1` | Lab/engineering IoT (ước tính) |
| Hanoi | 50 | `10.20.40.0/23` | 510 | `10.20.40.1` | Voice |
| Hanoi | 60 | `10.20.42.0/23` | 510 | `10.20.42.1` | Guest |
| Hanoi | 99 | `10.20.44.0/24` | 254 | `10.20.44.1` | Management |
| Da Nang | 70 | `10.30.0.0/18` | 16,382 | `10.30.0.1` | IoT/warehouse; đủ chứa 10k+ endpoints nếu tập trung ở site này |
| Da Nang | 30 | `10.30.64.0/20` | 4,094 | `10.30.64.1` | Logistics users/operations |
| Da Nang | 80 | `10.30.80.0/22` | 1,022 | `10.30.80.1` | WMS/warehouse services |
| Da Nang | 50 | `10.30.84.0/23` | 510 | `10.30.84.1` | Voice |
| Da Nang | 60 | `10.30.86.0/23` | 510 | `10.30.86.1` | Guest |
| Da Nang | 99 | `10.30.88.0/24` | 254 | `10.30.88.1` | Management |

### 4.4. Quy tắc gateway và DHCP

- Gateway `.1` trong bảng là **virtual IP** của HSRP/VRRP.
- Nếu dùng HSRP/VRRP: Core/Distribution A dùng `.2`, Core/Distribution B dùng `.3` cho từng SVI; virtual gateway dùng `.1`.
- DHCP server tập trung tại HQ Data Center: đề xuất `10.10.32.10`.
- DNS server nội bộ: đề xuất `10.10.32.11`.
- Các branch SVI cần DHCP Relay (`ip helper-address`) về DHCP server tại HQ.
- Scope DHCP phải loại trừ gateway ảo, địa chỉ thiết bị mạng, server và IP tĩnh.
- Phải định nghĩa DHCP scopes tương ứng với các VLAN thật sự được triển khai.

### 4.5. IPv6

- HQ: `2001:db8:10::/48`.
- Hanoi: `2001:db8:20::/48`.
- Da Nang: `2001:db8:30::/48`.
- Dùng một `/64` cho mỗi VLAN/subnet; ví dụ HQ VLAN 40: `2001:db8:10:40::/64`, Hanoi VLAN 20: `2001:db8:20:20::/64`, Da Nang VLAN 70: `2001:db8:30:70::/64`.
- WAN point-to-point có thể dùng `/127` từ `2001:db8:ffff::/48` nếu NOS hỗ trợ.
- `2001:db8::/32` là prefix dành cho tài liệu và ví dụ; không quảng bá như IPv6 public Internet.

### 4.6. WAN, tunnel và loopback

- Dùng `10.255.0.0/16` cho link transit point-to-point; ưu tiên `/31` nếu thiết bị hỗ trợ.
- Dùng `10.254.0.0/16` cấp `/32` cho Loopback0 router/switch L3.
- Dùng `10.253.0.0/16` cho địa chỉ tunnel overlay nếu mô hình cần IP tunnel riêng.
- Không sử dụng các dải WAN/loopback/tunnel làm subnet user VLAN.
- Agent phải lập bảng chi tiết từng link: Link ID, thiết bị/interface A, thiết bị/interface B, IPv4 A/B, IPv6 A/B, routing protocol.

---

## 5. Sơ đồ thiết bị và quy tắc topology

### 5.1. Thiết bị logic cần có

Agent phải tạo thiết kế theo các vai trò sau (tên có thể thay đổi nhưng phải nhất quán):

**HCMC HQ**
- Cặp Core/Distribution Layer 3 có khả năng HSRP/VRRP và routing.
- Access switch(es) cho user VLAN.
- WAN edge router(s) kết nối ISP-A/ISP-B.
- Data Center fabric: tối thiểu 2 Spine + 2 Leaf trong thiết kế mục tiêu, nếu image/resource cho phép.
- DHCP/DNS server node (có thể là Linux server mô phỏng).

**Hanoi R&D**
- Cặp L3 distribution/core hoặc cấu trúc collapsed-core có redundancy.
- Access switch(es) cho R&D/Engineering.
- WAN edge router(s).
- Compute/AI server node mô phỏng nếu cần chứng minh reachability.

**Da Nang Logistics**
- Cặp L3 distribution/core theo thiết kế mục tiêu.
- Access switch(es) cho Logistics, IoT và warehouse.
- WAN edge router(s).
- IoT/WMS endpoint hoặc Linux host mô phỏng.

**WAN/Shared services**
- ISP-A router và ISP-B router (hoặc ISP cloud nodes tương đương).
- Automation control node Ubuntu/Linux.
- Có thể thêm syslog/NTP server nếu cần kiểm chứng baseline configuration.

### 5.2. Quy tắc thiết kế topology

- Tên node theo chuẩn: `HCMC-CORE-SW01`, `HCMC-CORE-SW02`, `HCMC-EDGE-RTR01`, `HANOI-RND-RTR01`, `DANANG-LOG-RTR01`, `ISP-A-RTR01`, v.v.
- Tên interface và link ID phải có trong sơ đồ và link inventory.
- Phân biệt rõ L2 access/trunk, L3 routed links, ISP underlay, IPsec overlay, management network.
- Không kéo dài VLAN Layer 2 giữa ba thành phố trừ khi có yêu cầu cụ thể và thiết kế EVPN tương ứng.
- Dùng routed links giữa các thiết bị core/edge khi phù hợp để giảm miền STP.
- Đặt STP root primary/secondary rõ ràng theo VLAN.
- Cấu hình PortFast/edge và BPDU Guard trên access ports nếu thiết bị hỗ trợ.
- Cổng không sử dụng chuyển vào VLAN 999 và shutdown.
- Mỗi link có mục đích rõ ràng; loại bỏ kết nối thừa hoặc không có route/security policy tương ứng.

### 5.3. Hai mức triển khai

Agent phải mô tả riêng:

1. **Target Architecture:** kiến trúc doanh nghiệp đầy đủ, đáp ứng redundancy, dual ISP, EVPN-VXLAN, WLC/CAPWAP và ZTNA/SASE theo đề.
2. **Simulation Scope:** phần thực sự mô phỏng được với image, RAM/CPU và license hiện có.

Nếu lab không đủ tài nguyên, có thể thu gọn số access switch/host nhưng không được âm thầm bỏ yêu cầu HA. Mọi phần chưa mô phỏng phải ghi rõ là design-only/partially simulated và nêu lý do.

---

## 6. Cấu hình theo từng bước trong rubric

### Step 1 – Analysis & Logical Topology

**Đầu ra:**
- `diagrams/TVI_logical_topology.drawio` (hoặc SVG/PDF export).
- `diagrams/TVI_physical_topology.drawio` nếu tách riêng.
- `docs/architecture-decisions.md`.
- Bảng thiết bị/interface/link.

**Tiêu chí:** Có đủ ba site, ISP clouds, demarcation points, L2/L3 boundaries, VLAN/trust zones, Data Center fabric và WAN overlay.

### Step 2 – IP Addressing & Subnetting

**Đầu ra:**
- `ip-plan/ipv4-vlsm.csv` hoặc `.xlsx`.
- `ip-plan/ipv6-plan.md`.
- `ip-plan/link-addresses.csv`.
- `ip-plan/dhcp-scopes.md`.

**Tiêu chí:** subnet không overlap; đúng network/broadcast/mask/usable range; có gateway; đủ sức chứa hiện tại và tăng trưởng.

### Step 3 – Layer 2 Infrastructure & STP

**Cần cấu hình:**
- VLAN và tên VLAN.
- Access ports/trunk 802.1Q.
- LACP EtherChannel.
- RSTP hoặc MSTP; root primary/secondary.
- Port security, BPDU Guard/PortFast nếu được hỗ trợ.
- VLAN 999 cho unused ports và shutdown.

**Lệnh xác minh gợi ý:**
```text
show vlan brief
show interfaces trunk
show etherchannel summary
show spanning-tree
show spanning-tree root
show port-security
```

### Step 4 – First Hop Redundancy & IP Services

**Cần cấu hình:**
- HSRP hoặc VRRP cho gateway VLAN.
- Preemption và priority theo primary/secondary.
- DHCP/DNS tại HQ.
- DHCP Relay tại branch SVI/router.
- IPv4/IPv6 dual-stack theo khả năng image.

**Lệnh xác minh:**
```text
show standby brief
show vrrp
show ip dhcp binding
show ip interface brief
show ipv6 interface brief
```

### Step 5 – Underlay Routing (IGP)

**Cần cấu hình:**
- OSPF nội bộ từng site.
- Router ID ổn định, ưu tiên Loopback0.
- Advertise các subnet nội bộ cần thiết.
- Passive-interface trên user-facing VLAN.
- Reachability giữa các loopback trong cùng site.
- OSPFv3/IPv6 khi image hỗ trợ.

**Lệnh xác minh:**
```text
show ip ospf neighbor
show ip route ospf
show ip protocols
show ipv6 ospf neighbor
show ipv6 route ospf
ping <remote-loopback>
```

### Step 6 – Overlay Routing & WAN Edge

**Cần cấu hình:**
- eBGP với ISP-A/ISP-B.
- IPsec tunnel giữa HQ và branches; cân nhắc tunnel dự phòng qua ISP thứ hai.
- BGP inter-site qua overlay.
- Prefix filtering, route preference và default-route policy.
- NAT/PAT và local Internet breakout.
- DC EVPN-VXLAN/MP-BGP nếu image và lab support.

**Lệnh xác minh:**
```text
show ip bgp summary
show ip bgp
show crypto isakmp sa
show crypto ipsec sa
show interface tunnel
show ip route bgp
```

Tên lệnh IPsec/BGP phụ thuộc NOS/image; agent phải dùng đúng command reference của image đã chọn.

### Step 7 – Security & Hardening

**Policy tối thiểu:**

| Source zone | Destination | Policy đề xuất |
|---|---|---|
| Guest | Corporate / Management / Server | Deny |
| Guest | Internet | Permit theo NAT/firewall policy |
| IoT | Management | Deny, trừ flow quản trị được phê duyệt |
| IoT | IoT/WMS backend, DNS, DHCP, NTP | Permit đúng port/service cần thiết |
| Corporate | Server/DC | Permit theo nguyên tắc least privilege |
| Management | Network devices | Permit SSH/HTTPS/SNMPv3 từ admin/control node |
| Internet | Internal private networks | Deny unsolicited inbound |

**Cần cấu hình:** ACL hoặc Zone-Based Firewall, NAT overload, DHCP Snooping, DAI, Port Security, SSHv2; tắt Telnet/HTTP/SNMPv1/v2c nếu image hỗ trợ.

ZTNA/SASE cần được mô tả theo policy/architecture. Nếu không có nền tảng identity/SASE thật trong lab, không được tuyên bố đã triển khai đầy đủ ZTNA/SASE; ghi rõ phần nguyên lý/thiết kế và giới hạn mô phỏng.

### Step 8 – QoS

- Voice: đánh dấu DSCP EF.
- Video: có thể dùng AF31 theo checklist của đề.
- Cấu hình trust boundary, classification, marking, queuing/shaping trên WAN edge tùy NOS.
- Tạo lưu lượng thử nghiệm hoặc dùng traffic generator phù hợp.
- Chụp output policy counters trước/sau khi tạo traffic.

**Lệnh xác minh gợi ý:**
```text
show policy-map interface
show class-map
show policy-map
```

### Step 9 – Network Automation

Chọn **một** trong hai hướng: Python hoặc Ansible. Không cần làm cả hai trừ khi giảng viên yêu cầu.

**Python dependencies đề xuất:** `netmiko`, `pyyaml`, có thể dùng `napalm` nếu image/platform driver phù hợp.

**Ansible:** dùng network collections/module đúng NOS, ví dụ Cisco IOS nếu thiết bị thực tế là IOS.

#### Yêu cầu bắt buộc

1. Inventory ngoài source code: hostname, management IP, device_type/NOS, SSH port.
2. Không hardcode plaintext password/token. Dùng environment variables, interactive `getpass()` hoặc Ansible Vault.
3. Provision baseline: AAA, NTP, Syslog, banner và VLANs theo input payload.
4. Thu thập `show running-config` và `show ip interface brief` trước và sau khi cấu hình.
5. Backup có timestamp trong `backups/`.
6. Ghi log thành công/lỗi vào `logs/automation.log`.
7. Có exception handling cho timeout/authentication/SSH errors; một device lỗi không làm dừng toàn bộ inventory.
8. Idempotency: chạy lần hai không tạo thay đổi không cần thiết.
9. Không in password ra log.

**Cấu trúc thư mục đầu ra đề xuất:**
```text
automation/
├── inventory.yaml
├── .env.example
├── requirements.txt
├── auto_provision.py       # hoặc deploy_baseline.yml
├── backups/
├── logs/
└── README.md
```

**Lưu ý:** Starter code trong đề là ví dụ ban đầu, không nên sao chép nguyên trạng nếu còn thiếu yêu cầu. Cụ thể, script mẫu chỉ lưu running-config trước khi cấu hình và chưa thể hiện đầy đủ việc thu thập `show ip interface brief` trước/sau. Agent phải hoàn thiện đủ yêu cầu ở mục III.1.

### Step 10 – Testing, Verification & Documentation

**Đầu ra:**
- `tests/test-plan.md`.
- `tests/test-results.md`.
- `evidence/` chứa ảnh CLI/output/screenshot.
- Technical Explanation Report PDF.

Mỗi test case cần có: ID, mục tiêu, thiết bị nguồn/đích, lệnh thực hiện, expected result, actual result, evidence filename, Pass/Fail và ghi chú.

---

## 7. Ma trận kiểm thử tối thiểu

| Test ID | Nội dung | Cách chứng minh |
|---|---|---|
| T01 | VLAN tồn tại đúng | `show vlan brief` |
| T02 | Trunk chỉ mang VLAN cần thiết | `show interfaces trunk` |
| T03 | LACP EtherChannel up | `show etherchannel summary` |
| T04 | STP root đúng | `show spanning-tree root` |
| T05 | HSRP/VRRP hoạt động | `show standby brief` hoặc `show vrrp` |
| T06 | DHCP cấp IP tại HQ | Client nhận IP/gateway/DNS đúng |
| T07 | DHCP Relay tại branch | Client branch nhận lease từ DHCP HQ |
| T08 | OSPF adjacency up | `show ip ospf neighbor` |
| T09 | Loopback reachability | Ping loopback trong site |
| T10 | BGP ISP peering up | `show ip bgp summary` |
| T11 | Inter-site routing | Ping/traceroute giữa host ở các site |
| T12 | IPsec tunnel up | Crypto SA/tunnel status |
| T13 | Guest isolation | Guest ping/access corporate phải thất bại; Internet test được nếu lab có NAT/ISP |
| T14 | IoT restriction | IoT chỉ đến service được phép; truy cập management/corporate trái phép bị chặn |
| T15 | NAT/PAT | Kiểm tra translation table và truy cập simulated Internet |
| T16 | QoS marking/queue | Policy counters tăng khi tạo voice traffic |
| T17 | IPv6 dual-stack | Ping IPv6 giữa subnet/site được phép |
| T18 | Core/gateway failover | Shutdown primary link/device; gateway/route chuyển sang backup |
| T19 | WAN/ISP failover | Shutdown một ISP link/tunnel; traffic chuyển sang đường còn lại nếu đã thiết kế |
| T20 | Automation baseline | Script/playbook hoàn thành và log đúng |
| T21 | Automation backup | Có pre/post backup với timestamp của từng device |
| T22 | Automation idempotency | Chạy lần hai không có thay đổi không cần thiết |

Không ghi Pass khi chưa chạy và thu thập bằng chứng. Nếu một test không thực hiện được do image limitation, đánh dấu `Not Simulated` kèm lý do và phương án chứng minh thay thế.

---

## 8. Bố cục repository và deliverables đề xuất

Agent cần kiểm tra repository trước. Nếu repository đã có cấu trúc, ưu tiên tích hợp thay vì xóa/đổi tên hàng loạt.

```text
TVI_Project/
├── README.md
├── docs/
│   ├── requirements-traceability.md
│   ├── architecture-decisions.md
│   ├── implementation-guide.md
│   └── report-outline.md
├── diagrams/
│   ├── TVI_logical_topology.drawio
│   ├── TVI_physical_topology.drawio
│   └── exports/
├── ip-plan/
│   ├── ipv4-vlsm.csv
│   ├── ipv6-plan.md
│   ├── link-addresses.csv
│   └── dhcp-scopes.md
├── configs/
│   ├── hcmc/
│   ├── hanoi/
│   ├── danang/
│   ├── isp/
│   └── README.md
├── automation/
│   ├── inventory.yaml
│   ├── .env.example
│   ├── requirements.txt
│   ├── auto_provision.py       # hoặc deploy_baseline.yml
│   ├── backups/
│   ├── logs/
│   └── README.md
├── tests/
│   ├── test-plan.md
│   └── test-results.md
├── evidence/
│   ├── layer2/
│   ├── routing/
│   ├── wan-ipsec/
│   ├── security/
│   ├── qos/
│   ├── failover/
│   └── automation/
└── report/
    └── TVI_Technical_Explanation_Report.md
```

Nếu giảng viên yêu cầu PDF, agent có thể tạo source Markdown/LaTeX và hướng dẫn export PDF; PDF cuối chỉ được chốt sau khi có kết quả kiểm thử thật.

---

## 9. Các điểm mâu thuẫn/thiếu rõ ràng trong đề – không tự ý sửa

Agent phải ghi nhận các điểm sau trong `docs/requirements-traceability.md` hoặc README:

1. **Thời lượng:** Phần đầu/timeline ghi 6 tuần, nhưng Academic Integrity ghi 8 tuần. Dùng timeline 6 tuần làm kế hoạch làm việc tạm thời; nhóm cần xác nhận với giảng viên.
2. **Deadline:** Đề ghi “Sunday, November 17, 2026”. Ngày 17/11/2026 là thứ Ba. Không tự sửa deadline; yêu cầu nhóm xác nhận.
3. **Deliverables lạc đề:** Sau phần final submission cho network project lại có yêu cầu client/server scripts, custom packet/message structures, sequence diagram message/file transfer và deadlock/fragmentation. Nội dung này có vẻ không khớp với project thiết kế hạ tầng mạng. Không tự động thực hiện hoặc đưa vào báo cáo chính nếu chưa được giảng viên xác nhận.
4. **OSPF/EIGRP:** Bảng Step 5 ghi “OSPF/EIGRP”, trong khi các phần yêu cầu chính/checklist nhấn mạnh OSPF/OSPFv3. Chọn OSPF/OSPFv3 làm hướng chính; không tự thay bằng EIGRP.
5. **Topology mẫu và HA:** Hướng dẫn lab mẫu chỉ liệt kê một số node đơn giản (ví dụ một core switch HQ, một router branch), trong khi yêu cầu tổng thể nói không có single point of failure. Thiết kế mục tiêu cần redundancy; nếu lab rút gọn thì phải nêu rõ giới hạn.
6. **EVPN-VXLAN, WLC/CAPWAP, ZTNA/SASE:** Không phải mọi virtual image/platform đều hỗ trợ đầy đủ các tính năng này. Agent phải kiểm tra feature support của image trước khi viết cấu hình; không tạo lệnh giả hoặc tuyên bố đã triển khai khi không có kiểm chứng.
7. **Yêu cầu 99.99% uptime:** Đây là mục tiêu thiết kế; không thể chứng minh SLA thực tế chỉ bằng một buổi mô phỏng. Chỉ chứng minh cơ chế redundancy và failover.

---

## 10. Quy trình làm việc giao cho coding agent

Agent phải làm theo thứ tự sau:

### Phase 0 – Repository reconnaissance

1. Kiểm tra toàn bộ file/folder hiện có, README, config, topology và scripts.
2. Xác định nền tảng mục tiêu (EVE-NG/GNS3/CML), image vendor/version và danh sách image đang có.
3. Kiểm tra tài nguyên máy host/VM nếu có dữ liệu.
4. Không ghi đè/xóa file cũ trước khi báo cáo nội dung và đề xuất thay đổi.
5. Lập danh sách feature support/unsupported/unknown cho OSPFv3, BGP, IPsec, HSRP/VRRP, LACP, STP, EVPN-VXLAN, QoS, DHCP Snooping, DAI và WLC/CAPWAP.

### Phase 1 – Design artifacts

1. Tạo requirements traceability matrix.
2. Tạo logical topology và physical topology.
3. Tạo IP plan IPv4/IPv6 và link addressing.
4. Kiểm tra subnet overlap bằng script hoặc công cụ.
5. Chốt device naming, interface mapping, VLAN mapping và ASN.
6. Nêu rõ các giả định và câu hỏi cần giảng viên xác nhận.

### Phase 2 – Lab build and base configuration

1. Tạo/import topology theo image thực tế.
2. Cấu hình hostname, management IP, SSH, VLAN, access/trunk.
3. Cấu hình STP, LACP, HSRP/VRRP.
4. Cấu hình DHCP/DNS/Relay.
5. Lưu startup-config và backup giai đoạn.

### Phase 3 – Routing and WAN

1. Cấu hình OSPF/OSPFv3 trong site.
2. Kiểm tra loopback và subnet reachability.
3. Cấu hình eBGP ISP.
4. Cấu hình IPsec overlay và BGP inter-site.
5. Cấu hình NAT/PAT và local breakout.
6. Tách DC EVPN-VXLAN/MP-BGP thành phần riêng nếu platform hỗ trợ.

### Phase 4 – Security, QoS, automation

1. Triển khai ACL/security zones theo policy ở mục 6.
2. Cấu hình DHCP Snooping/DAI/Port Security khi được hỗ trợ.
3. Cấu hình QoS và kiểm tra counters.
4. Viết automation theo Python hoặc Ansible.
5. Test credential handling, backup, logging, error handling, idempotency.

### Phase 5 – Verification and documentation

1. Chạy toàn bộ test matrix.
2. Lưu raw CLI outputs và screenshot gốc.
3. Chỉ đánh dấu Pass khi có bằng chứng.
4. Cập nhật `test-results.md`.
5. Viết report khớp với topology, IP plan và config thực tế.
6. Tạo demo checklist 15 phút và rehearsal steps.

---

## 11. Tiêu chuẩn chất lượng và các điều agent không được làm

- Không bịa output `show` command, ping, traceroute, BGP neighbor, IPsec SA hoặc failover result.
- Không hardcode password, private key hoặc token trong source/inventory commit.
- Không để cấu hình trong report khác với cấu hình đã chạy.
- Không tạo subnet overlap hoặc dùng gateway không nằm trong subnet.
- Không dùng cùng một subnet ở hai site trừ khi có thiết kế overlay L2 được giải thích rõ.
- Không cấu hình EtherChannel đa chassis nếu thiết bị không hỗ trợ.
- Không tuyên bố EVPN-VXLAN/SD-WAN/ZTNA/SASE/WLC đã hoạt động nếu chỉ có sơ đồ hoặc mô tả.
- Không tự động sửa các mâu thuẫn trong đề; ghi rõ và yêu cầu nhóm xác nhận.
- Không bỏ qua các file đang có trong repository; bảo toàn thay đổi của nhóm.
- Mọi script phải có README hướng dẫn dependencies, inventory, cách chạy, expected output và xử lý lỗi.

---

## 12. Definition of Done

Project chỉ được xem là hoàn tất khi:

- [ ] Logical/Physical topology được xuất file và khớp cấu hình.
- [ ] IPv4 VLSM/IPv6 plan không overlap và có bảng link addressing.
- [ ] VLAN, trunk, LACP, STP hoạt động theo thiết kế.
- [ ] HSRP/VRRP và DHCP/DNS/Relay được kiểm thử.
- [ ] OSPF/OSPFv3 adjacency và routing nội bộ được kiểm thử.
- [ ] BGP ISP và inter-site được kiểm thử.
- [ ] IPsec tunnel được xác minh nếu thuộc simulation scope.
- [ ] ACL/NAT và Guest/IoT isolation được kiểm thử.
- [ ] QoS marking/queue được xác minh bằng counters hoặc traffic test.
- [ ] Automation có inventory, credential handling an toàn, pre/post collection, backup, log và idempotency.
- [ ] Failover được thực hiện và có bằng chứng.
- [ ] Report có traceability, topology, IP plan, rationale, test results và limitations.
- [ ] Demo 15 phút có kịch bản chạy thử.

---

## 13. Prompt giao việc cho coding agent

Copy nguyên prompt dưới đây sau khi đưa file này vào repository:

```text
You are the implementation engineer for the TVI Advanced Enterprise Network Design & Implementation project.

Read `TVI_Network_Design_Implementation_Brief.md` and the original assignment carefully before changing anything.

First inspect the existing repository, current topology, device images, configuration files, scripts, and README. Do not overwrite or delete existing work. Report the repository state, available images/NOS versions, supported features, unsupported features, and blockers.

Then implement the project in phases exactly as specified in the brief:
1. Requirements traceability, logical/physical topology, device/interface/link inventory.
2. IPv4 VLSM and IPv6 addressing files; validate that no subnets overlap.
3. Device baseline, VLANs, trunks, LACP, STP, HSRP/VRRP, DHCP/DNS/relay configurations.
4. OSPF/OSPFv3 underlay, BGP ISP/inter-site overlay, IPsec, NAT/PAT.
5. Security policies, QoS, and one automation implementation (Python Netmiko/NAPALM OR Ansible).
6. Test plan, evidence directory, technical report source, and 15-minute demo checklist.

Important constraints:
- Treat items marked [ĐỀ BÀI] as assignment requirements and [ĐỀ XUẤT] as editable design proposals.
- Do not invent CLI outputs or mark any test as passed unless it was actually executed in the lab.
- Verify every command against the exact NOS/image version. Do not assume vIOS supports EVPN-VXLAN, WLC/CAPWAP, ZTNA/SASE, or every security feature.
- If a feature is unsupported, document it as Not Simulated/Design Only with evidence and a realistic alternative; do not fake its configuration.
- Do not hardcode secrets. Use environment variables, getpass, or Ansible Vault.
- Automation must collect `show running-config` and `show ip interface brief` before and after changes, save timestamped backups, log errors, and be idempotent.
- Preserve existing repository work and make small, reviewable changes.
- Keep topology, IP plan, configs, test results, and report consistent.
- Do not claim 99.99% uptime from a short simulation; demonstrate and document failover mechanisms instead.
- Flag the assignment inconsistencies listed in section 9; do not silently resolve them.

Work incrementally. After each phase, provide:
(a) files created/modified,
(b) design decisions and assumptions,
(c) commands or tests executed and their actual outputs,
(d) unresolved issues and the next phase.

Before declaring completion, run static validation on all generated YAML/Python/config files, check subnet overlap, inspect the final repository tree, and produce a concise implementation summary. If lab execution is unavailable, clearly separate generated artifacts from verified runtime behavior.
```

---

## 14. Kết luận cho nhóm

Phần phù hợp nhất để chuẩn bị trước bằng tài liệu và code generation là **Step 1, Step 2, phần lớn Step 3–9 ở mức cấu hình/script/test plan**, cùng khung report. Phần bắt buộc phải có môi trường EVE-NG/GNS3 và bằng chứng chạy thật là **verification, failover, protocol interoperability và live demo**.

Nên bắt đầu bằng Phase 0–1: kiểm tra repo/image, chốt topology và IP plan. Chỉ sau khi biết image/NOS cụ thể mới sinh cấu hình CLI chi tiết, tránh tạo cấu hình đúng về lý thuyết nhưng không chạy được trên image đang dùng.
