# Yêu Cầu Kỹ Thuật và Ma Trận Truy Vết (Requirements Traceability Matrix)

Tài liệu này chi tiết hóa các yêu cầu từ Assignment 2 (*Advanced Enterprise Network Design & Implementation*) cho TechViet Innovations (TVI), đối chiếu với kiến trúc thiết kế và các bài kiểm tra xác minh.

---

## 1. Ma Trận Đối Chiếu Yêu Cầu – Thiết Kế – Kiểm Thử (RTM)

| Req ID | Hạng mục | Mô tả yêu cầu [ĐỀ BÀI] | Giải pháp Thiết kế [ĐỀ XUẤT] | Test Case ID | Trạng thái mô phỏng |
|---|---|---|---|---|---|
| **REQ-01** | Scalability | Quy mô 4.000+ internal users, 10.000+ IoT endpoints, mở rộng lên 10.000+ users vào 2030 | Quy hoạch phân tầng VLSM IPv4 (/19 corporate, /18 IoT) và phân cấp IPv6 /48 site | T01, T06 | Full Simulation (Design verified) |
| **REQ-02** | High Availability | Redundancy ở L2/L3, loại bỏ Single Point of Failure (SPOF) | Dual Core/Distribution, LACP EtherChannel, HSRP/VRRP, Dual WAN Uplinks | T03, T04, T05, T18 | Full Simulation |
| **REQ-03** | WAN Multi-Site | Kết nối 3 site: HCMC HQ, Hanoi R&D, Da Nang Logistics qua dual ISP | Dual ISP eBGP (AS 65101/65102), Site-to-Site IPsec/GRE Overlay | T10, T11, T12, T19 | Full Simulation |
| **REQ-04** | Local Breakout | Local Internet/Cloud breakout tại branch, không ép backhaul về HQ | NAT/PAT Overload tại Edge Routers từng site, Default route via local ISP | T15 | Full Simulation |
| **REQ-05** | Data Center Fabric | Spine-and-Leaf architecture, EVPN-VXLAN | Target Architecture: MP-BGP EVPN VXLAN; Lab Scope: Routed L3 Spine-Leaf with BGP underlay/overlay | T08, T10 | Lab Simplified / Target Documented |
| **REQ-06** | Campus LAN | Collapsed-Core/Three-tier, VLAN phân đoạn, chống loop L2 | Core-Distribution-Access, VLAN 10-99, 999, Rapid-PVST+/MSTP, BPDU Guard | T01, T02, T04 | Full Simulation |
| **REQ-07** | Network Segmentation | Phân đoạn Corporate, Guest, IoT, Voice, Server, Management | 8 VLAN chuẩn hóa, Zone-based Firewall/ACLs, ngắt L2 giữa các site | T01, T13, T14 | Full Simulation |
| **REQ-08** | Dual-Stack IP | Triển khai song song IPv4 và IPv6 trên toàn mạng | IPv4 VLSM Private (10.0.0.0/8) và IPv6 Global Unicast Documentation (2001:db8::/32) | T06, T07, T17 | Full Simulation |
| **REQ-09** | Routing Protocols | OSPF cho internal routing; BGP cho inter-site và ISP peering | OSPFv2/OSPFv3 Area 0 nội bộ site, MP-eBGP over IPsec giữa các site | T08, T09, T10, T11 | Full Simulation |
| **REQ-10** | IP Services | DHCP server tập trung tại HQ, DHCP Relay tại branch | Cisco IOS DHCP Pool tại HQ (hoặc Linux DHCP), `ip helper-address` trên SVI branch | T06, T07 | Full Simulation |
| **REQ-11** | Security & Hardening | DHCP Snooping, DAI, Port Security, SSHv2, Banner, Blackhole VLAN | Port-security access port, DHCP Snooping trên VLAN 40/60/70, shutdown unused ports vlan 999 | T01, T13, T14 | Full Simulation |
| **REQ-12** | Quality of Service | Ưu tiên traffic VoIP (DSCP EF) và Video (AF31) trên WAN | Modular QoS CLI (MQC): Class-map, Policy-map, Priority Queuing LLQ trên WAN interfaces | T16 | Full Simulation |
| **REQ-13** | Network Automation | Quản lý cấu hình bằng script Python hoặc Ansible | Python Netmiko + PyYAML: idempotency, pre/post backup, secret redaction, logging | T20, T21, T22 | Full Simulation |
| **REQ-14** | Wireless LAN | WLC và kiến trúc CAPWAP | Target Architecture: Centralized WLC + FlexConnect APs; Lab: Mô phỏng VLAN 60 (Guest) qua Switch port | - | Design-Only (Resource limitation) |
| **REQ-15** | ZTNA / SASE | Nguyên tắc Zero Trust Network Access | Target Architecture: SASE Edge/ZTNA Connector; Lab: Mô phỏng qua Zone-based ACL micro-segmentation | T13, T14 | Design-Only / Lab Simulated via ACL |

---

## 2. Ghi Nhận Điểm Mâu Thuẫn và Giả Định Cần Xác Nhận (Theo Mục 9 Brief)

| STT | Vấn đề trong đề bài | Phân tích & Tác động | Quyết định thiết kế tạm thời [ĐỀ XUẤT] |
|---|---|---|---|
| 1 | **Thời lượng dự án:** Timeline ghi 6 tuần, Academic Integrity ghi 8 tuần | Không ảnh hưởng trực tiếp cấu hình kỹ thuật nhưng ảnh hưởng tiến độ báo cáo | Lấy timeline 6 tuần làm chuẩn bàn giao theo kế hoạch |
| 2 | **Hạn nộp bài:** "Sunday, November 17, 2026" (thực tế 17/11/2026 là Thứ Ba) | Lỗi định dạng ngày tháng của đề gốc | Ghi nhận trong báo cáo và giữ mốc bàn giao trước ngày 17/11/2026 |
| 3 | **Deliverables lạc đề:** Xuất hiện yêu cầu client/server socket, custom packet, deadlock/fragmentation ở cuối đề | Đây là nội dung thuộc môn Lập trình mạng/Hệ điều hành, không khớp với Network Infrastructure Design | Tạm thời bỏ qua phần socket scripts, chỉ tập trung hoàn thành trọn vẹn 100% Network & Automation |
| 4 | **Lựa chọn IGP (OSPF vs EIGRP):** Bảng Step 5 ghi OSPF/EIGRP, checklist nhấn mạnh OSPFv3 | OSPF là chuẩn mở tiêu chuẩn công nghiệp, hoạt động hoàn hảo đa nền tảng | Chọn OSPFv2 (IPv4) và OSPFv3 (IPv6) đa site; không dùng EIGRP |
| 5 | **Topology rút gọn vs SLA 99.99%:** Lab mẫu chỉ có 1 core/1 edge nhưng yêu cầu HA không có SPOF | EVE-NG/GNS3 máy cá nhân bị giới hạn RAM/CPU; không thể chứng minh SLA 99.99% thời gian thực | Thiết kế Target đầy đủ SPOF; Lab Scope tinh giản thành 2 Core/Dist có HSRP và dual link để test failover |
| 6 | **Khả năng hỗ trợ EVPN-VXLAN / WLC:** Image vIOS-L2/vIOS-L3/IOL không hỗ trợ VXLAN encapsulation | Ép cấu hình VXLAN lên vIOS sẽ gây crash hoặc lệnh không nhận | Mô tả chi tiết EVPN-VXLAN trong Target Architecture; Lab chạy L3 Spine-Leaf fabric với MP-BGP overlay |
