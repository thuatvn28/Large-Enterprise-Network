# HỆ THỐNG KIỂM THỬ PHÒNG LAB TOÀN DIỆN (TVI LAB TEST SUITE)

Tài liệu này tổng hợp 30 check cho topology GNS3 gồm 17 node (16 router/switch và 1 VPCS). Test suite gồm kiểm tra cấu hình, kiểm tra logic automation và các truy vấn runtime; chỉ truy vấn live mới xác minh hành vi lab.

---

## 1. Cấu trúc thư mục kiểm thử

Tất cả các tài liệu kiểm thử được quy về một đầu mối duy nhất tại tài liệu này, các thư mục con chỉ lưu trữ mã nguồn kiểm thử thực thi:

```text
testing/
├── README.md                  # [Tài liệu tổng hợp] Toàn bộ kịch bản và hướng dẫn kiểm thử
├── lab_test_helper.py         # Utility kết nối GNS3 console (ports 5000-5032) & đối chiếu evidence
├── run_all_lab_tests.py       # Master Test Runner điều phối và in bảng tổng kết 30 bài kiểm thử
├── connectivity/              # test_connectivity.py (P2P WAN, IPsec, Inter-VLAN, Fabric)
├── routing/                   # test_routing.py (OSPFv2, eBGP Dual-ISP, Overlay BGP)
├── redundancy/                # test_redundancy.py (LACP Po1, HSRPv2, Rapid-PVST, IP SLA Failover)
├── security/                  # test_security.py (ACL Guest/IoT, VTY SSH, DAI, DHCP Snooping)
├── qos/                       # test_qos.py (MQC, LLQ, DSCP EF/AF31 Marking)
└── automation/                # test_automation.py (Inventory, Backup, Idempotency)
```

---

## 2. Chế độ chạy và giới hạn kết quả

Mặc định, `testing/run_all_lab_tests.py` chạy **offline audit**: test truy vấn có thể dùng file evidence/config làm đầu vào. Kết quả này không phải lab runtime và không nên được báo cáo là “30/30 lab tests passed”. Các file evidence hiện có còn mâu thuẫn với ASN/peer trong cấu hình nên các assertion được siết lại để phát hiện dữ liệu cũ.

Chạy với lab thực:

```powershell
python testing\run_all_lab_tests.py --require-live
```

Chế độ này không fallback sang evidence/config khi console của thiết bị không truy cập được. Các test chỉ kiểm tra cấu hình tĩnh vẫn là static checks; test failover yêu cầu lab live và thao tác failover được thực hiện riêng trong buổi kiểm chứng.

---

## 3. Ma trận chi tiết 30 Test Cases theo từng phân hệ

### 3.1. Phân hệ 1: Connectivity & P2P Reachability (`test_connectivity.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-CONN-01** | WAN Transit P2P Reachability | HCMC Edge Router | `ping 10.255.1.2`, `ping 10.255.1.6` | Ping thành công tới hai peer ISP-A/ISP-B; phải đọc kết quả ping, không chỉ tìm địa chỉ trong log BGP. |
| **T-CONN-02** | IPsec VTI Full-Mesh Inter-Site | 3 Edge Routers | `ping 10.253.12.2`, `ping 10.253.13.2` | Tunnels 12, 13, 23 ở trạng thái `UP-ACTIVE`, tỷ lệ ping thành công 100% (RTT < 5ms). |
| **T-CONN-03** | DC Spine-Leaf Fabric Reachability | HCMC Spine & Leaf | `ping 10.254.10.5`, `show ip ospf neighbor` | Kết nối L3 Spine-Leaf đạt trạng thái OSPF FULL, ping thông suốt toàn fabric. |
| **T-CONN-04** | Inter-VLAN Gateway Connectivity | Core Switches | `show standby brief`, `ping <VIP>` | Toàn bộ Virtual Gateway `.1` phản hồi ping với độ trễ < 2ms. |
| **T-CONN-05** | Central Services Server Reachability | HQ Core & Server | `ping 10.10.32.10`, `ping 10.10.32.11` | Dịch vụ DHCP/DNS tập trung trong VLAN 30 reachable từ tất cả các chi nhánh. |

---

### 3.2. Phân hệ 2: Routing Protocols (`test_routing.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-ROUT-01** | Dual-ISP eBGP Peering | Edge Routers | `show ip bgp summary` | 6 phiên eBGP tới ISP-A (AS 65101) và ISP-B (AS 65102) đạt trạng thái `Established`. |
| **T-ROUT-02** | Overlay Inter-Site eBGP | Edge Routers | `show ip bgp summary` | Thiết lập phiên BGP qua IPsec Tunnel (Tunnel12, Tunnel13, Tunnel23), trao đổi prefix các site. |
| **T-ROUT-03** | BGP Local-Preference Policy | Edge Routers | `show ip bgp 0.0.0.0` | Lưu lượng ưu tiên đi qua ISP-A (Local-Pref 150), dự phòng qua ISP-B (Local-Pref 100). |
| **T-ROUT-04** | Internal OSPF Area 0 Full Adjacency | Core Switches, DC Spine/Leaf | `show ip ospf neighbor` | 100% các liên kết transit L3 đạt trạng thái `FULL/ -`, không có flapping. |
| **T-ROUT-05** | OSPF Passive-Interface Enforcement | Mọi Router/L3 Switch | `show ip ospf interface` | `passive-interface default` kích hoạt, chỉ mở Hello trên cổng transit P2P. |
| **T-ROUT-06** | Outbound Route Filtering | Edge Routers | `show ip prefix-list` | Chỉ quảng bá prefix aggregate /16 của site ra ISP (`PL-HCMC-OUT`, v.v.), chặn rò rỉ subnet nội bộ. |

---

### 3.3. Phân hệ 3: Redundancy & High Availability (`test_redundancy.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-RED-01** | LACP EtherChannel Aggregation | Core Switches | `show etherchannel summary` | Port-Channel 1 đạt cờ `(SU)` (Layer 2, In-use), các cổng thành viên mang cờ `(P)` (bundled). |
| **T-RED-02** | HSRPv2 Active/Standby Load-Sharing | Core Switches | `show standby brief` | Core 1 Active cho VLAN 10, 40, 60, 80; Core 2 Active cho VLAN 50, 70, 99. Preempt kích hoạt. |
| **T-RED-03** | Rapid-PVST+ Root Bridge Distribution | Core Switches | `show spanning-tree root` | Phân chia Root Bridge theo VLAN, tối ưu đường truyền không bị chặn (blocked) trên liên kết chính. |
| **T-RED-04** | WAN Failover | Edge Routers | Ping liên tục, `show ip route`, log IP SLA/BGP khi ngắt ISP-A | Phải chứng minh chuyển đường và đo thời gian bằng lab; log mô phỏng/lưu cũ không được tính. |

---

### 3.4. Phân hệ 4: Network Security & Hardening (`test_security.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-SEC-01** | Cô lập mạng Khách (Guest Isolation) | Core Switches | `show ip access-lists ACL-GUEST-IN` | Chặn toàn bộ truy cập từ Guest (VLAN 60) vào dải nội bộ RFC1918 `10.0.0.0/8`, chỉ cho phép DNS/DHCP và Internet. |
| **T-SEC-02** | Cô lập mạng IoT (IoT Isolation) | Core Switches | `show ip access-lists ACL-IOT-IN` | Chặn IoT (VLAN 70) vào mạng người dùng, chỉ cho phép đẩy telemetry qua MQTT TCP 1883 về Data Center Server. |
| **T-SEC-03** | Khóa cổng VTY Quản trị SSH | Mọi Router / Switch | `show line vty 0 4` | Cổng VTY chỉ chấp nhận kết nối SSH từ dải Management (VLAN 99), chặn hoàn toàn các subnet khác. |
| **T-SEC-04** | Bảo vệ L2: DHCP Snooping & DAI | Access Switches | `show ip dhcp snooping`, `show ip arp inspection` | Cổng người dùng untrusted không thể gửi gói DHCP Offer hoặc giả mạo gói tin ARP. |
| **T-SEC-05** | Bảo vệ L2: Port Security & BPDU Guard | Access Switches | `show port-security interface` | Giới hạn tối đa 2 địa chỉ MAC trên mỗi cổng access, chế độ `restrict`, kích hoạt BPDU Guard chống loop. |
| **T-SEC-06** | Miễn trừ NAT cho VPN Overlay | Edge Routers | `show ip nat translations` | Gói tin trao đổi giữa 3 site qua IPsec Tunnel giữ nguyên IP nguồn private, không bị NAT dịch địa chỉ. |

---

### 3.5. Phân hệ 5: Quality of Service (`test_qos.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-QOS-01** | Phân loại lưu lượng DSCP | Edge Routers | `show class-map` | Class-map `CM-VOICE` khớp DSCP EF, `CM-VIDEO` khớp DSCP AF31, `CM-SIGNAL` khớp CS3. |
| **T-QOS-02** | Hàng đợi ưu tiên LLQ | Edge Routers | `show policy-map PM-WAN-EDGE-QOS` | Voice được cấp hàng đợi ưu tiên cao nhất (`priority percent 20`), Video được bảo đảm băng thông 30%. |
| **T-QOS-03** | Áp dụng Policy-Map lên WAN | Edge Routers | `show run interface Gi0/1` | Lệnh `service-policy output PM-WAN-EDGE-QOS` được gắn trên toàn bộ các cổng WAN hướng ISP. |
| **T-QOS-04** | Thống kê gói tin QoS | Edge Routers | `show policy-map interface` | Bộ đếm gói tin (packet counters) tăng trên các class tương ứng khi có luồng lưu lượng truyền qua. |

---

### 3.6. Phân hệ 6: Infrastructure Automation (`test_automation.py`)
| Test ID | Hạng mục kiểm tra | Thiết bị mục tiêu | Lệnh / Thao tác kiểm chứng | Tiêu chí ĐẠT (Pass Criteria) |
|---|---|---|---|---|
| **T-AUTO-01** | Inventory & Credential Protection | Automation Host | `test_auto_01_inventory_credential_security` | Inventory bao gồm 16 router/switch, không chứa mật khẩu hay secret plaintext. VPCS test endpoint không dùng SSH quản trị và không phải DHCP/DNS server. |
| **T-AUTO-02** | Baseline & Dynamic VLAN Payload | Automation Host | `test_auto_02_baseline_and_vlan_payload` | Phân tích cú pháp file `vlan_payload.yaml` và sinh lệnh cấu hình VLAN/NTP/Syslog chuẩn xác. |
| **T-AUTO-03** | Automated Backup & Masking | Automation Host | `backup_configs.py` | Tạo tệp sao lưu cấu hình có timestamp trong `automation/backups/`, tự động che mật khẩu bằng `********`. |
| **T-AUTO-04** | Provisioning Idempotency | Automation Host | `test_auto_04_provisioning_idempotency` | Chạy lại lệnh nhiều lần không làm thay đổi trạng thái mong muốn hoặc sinh thêm cấu hình thừa. |
| **T-AUTO-05** | Fault-Tolerance & Timeout Handling | Automation Host | `test_auto_05_fault_tolerance` | Khi có thiết bị offline, script ghi log lỗi và tiếp tục thực thi các thiết bị còn lại mà không bị dừng đột ngột. |

---

## 4. Hướng dẫn thực thi kiểm thử

### 4.1. Chạy offline audit (không chứng minh lab runtime)
Chạy lệnh sau tại thư mục gốc của dự án:

```powershell
python testing\run_all_lab_tests.py
```

Để yêu cầu truy vấn thiết bị live, dùng `python testing\run_all_lab_tests.py --require-live`. Các test có thể báo lỗi nếu GNS3 chưa chạy hoặc bằng chứng offline chưa khớp; đó là trạng thái cần điều tra, không nên bỏ qua để lấy tổng PASS.

### 4.2. Chạy từng bộ kiểm thử chuyên biệt
Khi muốn cô lập và kiểm tra sâu một phân hệ cụ thể:

```powershell
# 1. Kiểm thử kết nối thông suốt
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/connectivity/test_connectivity.py

# 2. Kiểm thử giao thức định tuyến
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/routing/test_routing.py

# 3. Kiểm thử dự phòng & chuyển mạch failover
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/redundancy/test_redundancy.py

# 4. Kiểm thử an ninh mạng & ACL
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/security/test_security.py

# 5. Kiểm thử chất lượng dịch vụ QoS
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/qos/test_qos.py

# 6. Kiểm thử tự động hóa & sao lưu
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" testing/automation/test_automation.py
```
