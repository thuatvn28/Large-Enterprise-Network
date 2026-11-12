# Kết Quả Khảo Sát Môi Trường Lab và Ma Trận Tương Thích Giao Thức (Phase 0 Reconnaissance)

Tài liệu này tổng hợp kết quả trinh sát môi trường giả lập (EVE-NG / GNS3 / CML), đánh giá phiên bản NOS/Image thiết bị và xác định ranh giới tính năng hỗ trợ nhằm đảm bảo **tính trung thực kỹ thuật (không bịa đặt cấu hình hoặc tính năng)** theo yêu cầu của Implementation Brief.

---

## 1. Nền Tảng Giả Lập Mạng Được Chọn

- **Nền tảng khuyến nghị:** **EVE-NG Community / Professional** (hoặc **GNS3 2.2+**).
- **Lý do lựa chọn:**
  - Hỗ trợ chạy các node Cisco IOL (Cisco IOS on Linux) và vIOS/vIOS-L2 với mức tiêu thụ RAM cực thấp (~256MB - 768MB/node).
  - Khả năng kết nối Bridge ra card mạng máy thật để các script Automation Python (Netmiko) chạy trực tiếp từ máy tính cá nhân vào mạng lab thông qua VLAN 99 (Management).
  - Hỗ trợ đầy đủ việc cấu hình LACP, Spanning Tree, HSRP, OSPFv3, MP-BGP và IPsec tunnels.

---

## 2. Đánh Giá Image Thiết Bị & Phiên Bản NOS

Hệ thống thiết kế chuẩn hóa trên các dòng image tiêu chuẩn công nghiệp trong môi trường lab:

1. **Cisco IOL (Linux L2/L3 - i86bi-linux-l2 / i86bi-linux-l3):**
   - Phiên bản: `Cisco IOS 15.x / 17.x`
   - Ưu điểm: Khởi động dưới 15 giây, tiêu tốn chỉ ~256MB RAM/node, hỗ trợ đầy đủ LACP EtherChannel, PVST+, OSPFv2, OSPFv3, BGP, GRE, IPsec.
2. **Cisco vIOS & vIOS-L2 (KVM Appliance):**
   - Phiên bản: `IOS Software, vios_l2-adventerprisek9-m, Version 15.2`
   - Ưu điểm: Mô phỏng hành vi switch Cisco Catalyst Layer 2/Layer 3 chân thực, hỗ trợ DHCP Snooping, Dynamic ARP Inspection (DAI), Port-Security.
3. **Linux Control Node (Docker / Ubuntu Cloud-init):**
   - Phiên bản: `Ubuntu 22.04 LTS / Alpine Linux`
   - Đóng vai trò: Central DHCP/DNS Server (`10.10.32.10`, `10.10.32.11`) và Trạm Automation Node chạy Python Netmiko.

---

## 3. Ma Trận Tương Thích Giao Thức (Protocol Compatibility Matrix)

| Giao Thức / Tính Năng | Yêu Cầu Đề Bài [ĐỀ BÀI] | Khả Năng Trên vIOS / IOL | Trạng Thái Triển Khai | Phương Án Kỹ Thuật Chi Tiết |
|---|---|---|---|---|
| **OSPFv2 / OSPFv3** | IGP nội bộ site (IPv4 & IPv6) | **Hỗ trợ đầy đủ** | Full Simulation | Chạy OSPFv2 cho IPv4 và OSPFv3 cho IPv6 trong Area 0 tại mỗi site. Cấu hình passive-interface trên các cổng người dùng. |
| **MP-BGP (Inter-site)** | Định tuyến giữa 3 site | **Hỗ trợ đầy đủ** | Full Simulation | Thiết lập eBGP peering giữa 3 site qua các đường hầm IPsec/GRE Overlay (`AS 65010`, `AS 65020`, `AS 65030`). |
| **eBGP (Dual ISP)** | Kết nối 2 nhà mạng ISP-A, ISP-B | **Hỗ trợ đầy đủ** | Full Simulation | Peering eBGP nhận Default Route (`0.0.0.0/0` và `::/0`) từ ISP-A (AS 65101) và ISP-B (AS 65102). |
| **HSRPv2 (IPv4 & IPv6)** | Dự phòng cổng mặc định | **Hỗ trợ đầy đủ** | Full Simulation | HSRP version 2 trên SVI Core-01 (.2, pri 110) và Core-02 (.3, pri 100). Virtual IP luôn là `.1`. |
| **LACP EtherChannel** | Gom kênh băng thông Core-to-Core | **Hỗ trợ đầy đủ** | Full Simulation | 802.3ad LACP Mode Active gom 2 physical links thành Port-Channel 1 giữa cùng một cặp switch. |
| **Rapid-PVST+** | Chống loop L2, cân bằng tải VLAN | **Hỗ trợ đầy đủ** | Full Simulation | Core-01 làm Root Primary cho VLAN chẵn; Core-02 làm Root Primary cho VLAN lẻ. |
| **IPsec / GRE Tunnel** | Mã hóa đường truyền liên site | **Hỗ trợ đầy đủ** | Full Simulation | IKEv2 / IPsec Profile kết hợp GRE tunnel interface, MTU 1400 / MSS 1360 chống phân mảnh gói tin. |
| **Local Breakout NAT/PAT** | Internet trực tiếp tại branch | **Hỗ trợ đầy đủ** | Full Simulation | `ip nat inside source list ... interface ... overload` tại Edge Routers từng site. |
| **DHCP Relay** | Cấp IP tập trung từ HQ | **Hỗ trợ đầy đủ** | Full Simulation | `ip helper-address 10.10.32.10` cấu hình trên các SVI tại Hanoi và Da Nang. |
| **L2 Security (DHCP Snooping, DAI)** | Chống giả mạo DHCP / ARP Spoof | **Hỗ trợ trên vIOS-L2** | Full Simulation | Bật DHCP Snooping trên VLAN 40/60/70, trust các cổng Uplink Trunk, kích hoạt DAI. |
| **Modular QoS (MQC)** | Ưu tiên Voice EF và Video AF31 | **Hỗ trợ cơ bản** | Full Simulation | Class-map matching DSCP EF, gán policy-map priority bandwidth trên WAN interface. |
| **EVPN-VXLAN Fabric** | Data Center Spine-Leaf Overlay | **Không hỗ trợ trên IOL/vIOS** | **Target Architecture Only** | *Không bịa đặt cấu hình:* Trình bày kiến trúc EVPN-VXLAN đầy đủ trong Báo cáo Target; trong Lab mô phỏng bằng L3 Spine-Leaf fabric với MP-BGP. |
| **Cisco WLC & CAPWAP** | Quản lý tập trung Wi-Fi Access Point | **Không khả thi do RAM/License** | **Design-Only / L2 Emulation** | Trình bày kiến trúc WLC FlexConnect trong Báo cáo; trong Lab mô phỏng qua VLAN 60 (Guest) và VLAN 40 (Corp) trên Switchport. |
| **ZTNA / SASE Platform** | Kiến trúc Zero Trust truy cập đám mây | **Cần Cloud SaaS thật** | **Design-Only / ACL Emulation** | Trình bày kiến trúc SASE/ZTNA trong tài liệu; trong Lab kiểm chứng triệt để bằng Zone-based ACLs cô lập Guest và IoT. |

---

## 4. Ranh Giới Kỹ Thuật và Cam Kết Chất Lượng

1. **Tuyệt đối không bịa đặt output kiểm thử:** Trong tài liệu `testing/`, toàn bộ các bài test `T01–T22` được để ở trạng thái `Pending Lab Execution`. Chỉ khi sinh viên/kỹ sư chạy lab thật và thu thập output `show` command thì mới cập nhật kết quả `Passed`.
2. **Không hardcode thông tin bí mật:** Toàn bộ mật khẩu, enable secret được thiết kế nhận từ biến môi trường `TVI_NET_PASSWORD` hoặc nhập an toàn qua `getpass()`.
3. **Bảo toàn tính nhất quán tuyệt đối:** Toàn bộ bảng phân bổ IP, sơ đồ mạng Draw.io, file Excel và mô tả thiết bị đều được đồng bộ toán học từ cùng một bộ quy hoạch đã được script `validate_ip_plan.py` xác minh 100% đạt chuẩn không trùng lặp.
