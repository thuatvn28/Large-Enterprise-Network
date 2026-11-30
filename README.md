# Assignment 2 — Large Enterprise Network Design and Implementation

Repository thiết kế, mô phỏng, cấu hình và kiểm chứng mạng doanh nghiệp đa địa điểm cho TechViet Innovations (TVI): trụ sở HCMC, campus R&D Hà Nội, trung tâm Logistics Đà Nẵng; WAN/ISP, data center, người dùng nội bộ, IoT, khách và nhân sự từ xa.

## Trạng thái hiện tại (cập nhật 2026-11-30)

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Phase 0 – Yêu cầu, ma trận tương thích giao thức | Xong | `docs/01-requirement-analysis/` |
| Phase 1 – Kiến trúc, topology, IP/VLAN | Xong (PASS) | `validate_ip_plan.py`: 46 khối IPv4 + 6 khối IPv6, 0% overlap; spreadsheet `.xlsx` đã sinh lại |
| Phase 2 – L2, HSRP, DHCP | Xong (PASS) | HSRPv2 tách group IPv4 `V` / IPv6 `100+V`, `preempt` + `track 10`; cổng Access theo đúng layout vIOS-L2 4x4 (`Gi0/3`, `Gi1/0-2`) |
| Phase 3 – OSPF, BGP, WAN/overlay | Xong (PASS) | `validate_phase3_configs.py`: 63/63 PASS; OSPF P2P đối xứng, IPv6 `/127`, tunnel chính qua ISP-A + tunnel dự phòng `Tunnel112/113/123` qua ISP-B, IXP ISP-A↔ISP-B |
| Phase 4 – Security, NAT, QoS, Automation | Xong (PASS) | `validate_phase4_configs.py`: 60/60 PASS; đã bổ sung cho phép HSRPv2 multicast (`224.0.0.102:1985` / `ff02::66:2029`) trong `ACL-IOT-IN` & `ACL-GUEST-IN`; quét secret trên toàn bộ 55 file `.cfg` (0 plaintext secret) |
| **Lab GNS3 (`TVI-Lab.gns3`)** | **20 node / 32 link, 0 lệch cổng** | `port_name_format` vIOS-L2 là `GigabitEthernet{1}/{0}`; `HQ-SERVICES-SRV01` dùng vIOS-L3; 3 VPCS client + link IXP. Nạp cấu hình bằng `automation/scripts/bootstrap_gns3_consoles.py` |
| **Evidence thật (`evidence/`)** | **Đã thu 8/8 file LIVE (cần re-capture sau khi fix ACL/OSPF)** | Đã có capture thật từ GNS3 (`2026-11-30`). Cần chạy lại `bootstrap_gns3_consoles.py` + `collect_evidence.py` trên GNS3 để cập nhật HSRP Vl70, OSPF Router-ID, DHCP chi nhánh & QoS counter > 0 |
| Báo cáo PDF (`technical-report.pdf`) | **Đã cập nhật kèm CLI evidence** | [technical-report.pdf](docs/report/technical-report.pdf) xuất từ [TVI_Enterprise_Network_Technical_Report.md](docs/report/TVI_Enterprise_Network_Technical_Report.md); gói ZIP nộp bài đóng gói khi sẵn sàng bằng `python automation/tools/build_submission_package.py` |

> **Nguyên tắc kiểm chứng:** Luôn phân tách rõ giữa kiểm toán tĩnh (`validate_phase*.py`), unit test offline (`test_auto_provision.py`), và bằng chứng chạy thật trên GNS3 (`evidence/`). Khi trình diễn demo trực tiếp (Rubric Tiêu chí 6 – 15%), mọi kịch bản failover và kiểm tra CLI phải tái hiện đúng như trong báo cáo.

## Mục tiêu và phạm vi

- Hỗ trợ ≥ 4.000 người dùng, 10.000 IoT, có khả năng mở rộng; uptime 99,99%; không có điểm lỗi đơn.
- Phân tách Corporate, Engineering, Logistics/IoT, Guest, Management bằng VLAN, ACL và zone.
- WAN 3 site (BGP/IPsec), NAT/PAT, Internet trực tiếp từ chi nhánh.
- IPv4 VLSM + IPv6 phân cấp; HSRP/VRRP, LACP, STP, DHCP relay, QoS (EF voice, AF31 video), DHCP Snooping/DAI/Port Security.
- Automation Python (Netmiko) hoặc Ansible: baseline, VLAN, backup, logging, không hardcode mật khẩu.
- Làm thật trên lab: L2, HSRP, DHCP, OSPF, BGP, IPsec, NAT, ACL, QoS, automation.
- **Chỉ mô tả trong báo cáo (không chạy được trên vIOS):** EVPN-VXLAN, SD-WAN, ZTNA/SASE, WLC/CAPWAP. Phải ghi rõ giới hạn này trong `protocol-compatibility-matrix.md` và báo cáo.

## Cấu trúc repository

```text
Assignment-2/
├── README.md
├── docs/
│   ├── 01-requirement-analysis/
│   ├── 02-network-design/
│   ├── 03-ip-addressing/
│   ├── 04-layer2-ip-services/
│   ├── 05-routing-wan/
│   ├── 06-security-qos-automation/
│   └── report/                 # technical-report.pdf
├── lab/{eve-ng,gns3}/project-files/, lab/topology/
├── configurations/{hq-hcmc,branch-hanoi,branch-danang,isp,shared}/
├── automation/{inventory,scripts,playbooks,backups,logs,tests}/ + requirements.txt
├── testing/{connectivity,routing,redundancy,security,qos,automation}/
└── evidence/{topology,configurations,verification,failover}/
```

## Quyết định cổng (làm ngay, trước mọi việc khác)

| Câu hỏi | Hạn | Nếu "không" thì |
|---|---|---|
| Có image vIOS + vIOS-L2 và máy ≥ 16 GB RAM chạy được EVE-NG/GNS3? | Tối 14/11 | Xin giảng viên duyệt Packet Tracer **ngay** (cần pre-approval), hoặc dùng máy bạn khác trong nhóm |
| Deadline thật là ngày nào? (đề ghi "17/11/2026"; đề cũng nhắc 6 tuần và 8 tuần) | Tối 14/11 | Dùng lịch rút gọn bên dưới |
| Repo public hay private? (đề tự mâu thuẫn) | Hỏi giảng viên | Mặc định private, không đưa secret hoặc image lên |

## Phân công (đã cân bằng lại)

Thiết kế đã xong nên tải chuyển sang lab, evidence và báo cáo. Cả ba cùng chốt hostname, VLAN, subnet trước khi sửa cấu hình.

### Thành viên 1 — Thiết kế, bảo mật/QoS trên lab, báo cáo phần 1–4
- **Dựng lab Hà Nội + Đà Nẵng + ISP** (song song với thành viên 2 làm HCMC): nạp cấu hình từ `configurations/branch-*` và `isp/`, chạy OSPF, BGP, IPsec phía chi nhánh.
- **Bước 7 – Security:** ACL Guest/Corp/IoT, NAT overload, DHCP Snooping, DAI, Port Security, SSHv2/SNMPv3 – chạy runtime và thu evidence.
- **Bước 8 – QoS:** policy-map, marking DSCP, ưu tiên VoIP trên WAN – chạy runtime và thu evidence.
- **Báo cáo phần 1–4 (60% rubric):** executive summary, sơ đồ Draw.io (gắn nhãn interface, subnet, VLAN, trust zone), IP schema, rationale (OSPF/BGP/STP/HSRP và phần lý thuyết EVPN-VXLAN, SD-WAN, ZTNA, CAPWAP).
- Cập nhật tài liệu thiết kế nếu lab bắt buộc đổi subnet/VLAN.

### Thành viên 2 — Lab HCMC, L2/L3 và đường găng
- Dựng EVE-NG/GNS3, upload image, fix permissions, dựng topology HCMC (core, distribution, edge).
- **Bước 3–6 trên HCMC:** VLAN, trunk, LACP, Rapid-PVST + root bridge, HSRP (priority 110, preempt), DHCP/DNS tập trung và relay, OSPF, eBGP với ISP, IPsec.
- Xuất `show running-config` thật (startup-config) của **mọi** thiết bị vào `configurations/`, đối chiếu với file thiết kế tĩnh và sửa nếu lệch.
- Chuẩn bị node automation (Ubuntu/Docker) nối VLAN 99, bảo đảm SSH tới mọi thiết bị.
- Là người **chốt lab chạy được trước** để hai bạn kia có chỗ test; nếu bị kẹt ở image/RAM, báo nhóm ngay.

### Thành viên 3 — Automation, kiểm thử runtime, evidence, báo cáo phần 5–7 và demo
- **Bước 9:** chạy script/playbook trên lab thật (hiện chỉ có mock test), kiểm tra xử lý node chết, idempotent, log `automation.log`, backup có timestamp vào `automation/backups/`.
- Chạy toàn bộ test plan runtime: ping/traceroute, OSPF/BGP neighbor, DHCP lease, NAT translation, ACL, QoS, **failover** (shutdown core link khi đang ping liên tục, ghi thời gian hội tụ, mục tiêu < 3 phút).
- Chụp và đặt tên evidence: `ospf-neighbor-hcmc-YYYYMMDD.png`, che dữ liệu nhạy cảm.
- **Báo cáo phần 5–7:** security/QoS/automation, testing và failover, format; tổng hợp PDF có mục lục, số trang.
- Viết kịch bản demo 15 phút và dẫn dắt buổi demo.

### Chéo vai trò (bắt buộc)
Đề yêu cầu mỗi người giải thích được **100% code và cấu hình** trong bảo vệ, nếu không bị 0 điểm phần đó. Mỗi người phải đọc và diễn tập giải thích phần của hai người còn lại ít nhất một lần trước demo. Phần văn bản do AI hỗ trợ phải được viết lại theo cách hiểu của nhóm (rubric 7 trừ điểm văn bản AI chưa chỉnh sửa).

## Lịch làm việc (giả định hạn chót 17/11/2026 23:59; nếu hạn dài hơn thì giãn đều)

| Thời điểm | Mục tiêu | Chủ trì |
|---|---|---|
| Tối 14/11 | Chốt cổng quyết định (image, máy, deadline). Bắt đầu dựng EVE-NG. | Cả nhóm |
| 15/11 sáng | Lab HCMC lên được (node xanh, SSH được từ automation node). | TV2 |
| 15/11 chiều | HCMC: L2, HSRP, DHCP, OSPF chạy; Hà Nội/Đà Nẵng/ISP nạp cấu hình, BGP Established. | TV2, TV1 |
| 15/11 tối | IPsec và đi ngang site; bắt đầu thu evidence connectivity. | TV1, TV3 |
| 16/11 sáng | Security + QoS + NAT chạy runtime; automation chạy trên lab thật. | TV1, TV3 |
| 16/11 chiều | Failover test, thu evidence cuối; xuất startup-config toàn bộ. | TV2, TV3 |
| 16/11 tối | Hoàn tất báo cáo, đóng gói zip theo cấu trúc nộp, gỡ claim không có evidence. | Cả nhóm |
| 17/11 | Diễn tập demo 15 phút, dự phòng sự cố, nộp trước 23:59. | Cả nhóm |

**Phương án cắt phạm vi nếu lab chậm:** giữ (1) L2 + HSRP + failover, (2) OSPF + eBGP + IPsec cơ bản, (3) ACL + NAT, (4) một script backup/VLAN chạy được. QoS và các bảo mật phụ làm sau, ghi rõ phần chưa kiểm chứng.

## Quy ước Git và bằng chứng đóng góp

- Mỗi người commit phần của mình bằng tài khoản riêng, commit nhỏ và thường xuyên, message rõ ràng (ví dụ `feat(hcmc): HSRP on core switches`). Commit log là bằng chứng chấm đóng góp cá nhân.
- Không commit mật khẩu, khóa riêng, token, hay image Cisco. Dùng credential lab riêng.
- Không ghi đè cấu hình chuẩn bằng backup do automation sinh ra.

## Gói nộp bài

Khi đóng gói, sắp xếp lại theo yêu cầu của đề:

```text
TVI_Project_GroupXX/
├── Report/TVI_Technical_Explanation_Report.pdf
├── Configurations/{HQ_Startup_Configs,Hanoi_Startup_Configs,DaNang_Startup_Configs}/
└── Automation/{inventory.yaml, auto_provision.py hoặc deploy_baseline.yml, backups/}
```

## Checklist trước khi nộp

- [ ] Hostname đúng quy ước (HCMC-CORE-SW01, HANOI-RND-RTR01, DANANG-LOG-SW01…).
- [ ] Mọi cấu hình trong zip là `running-config` xuất từ lab thật, khớp bảng IP và sơ đồ.
- [ ] Evidence có: `show ip route`, `show ip bgp summary`, ping/traceroute, OSPF neighbor, ACL hit count, NAT translation, policy-map, failover.
- [ ] Failover làm lại được trên demo, hội tụ < 3 phút.
- [ ] Script chạy sạch, có xử lý timeout/auth, không mật khẩu plaintext, log và backup sinh ra đúng chỗ.
- [ ] Báo cáo PDF có mục lục, số trang, sơ đồ độ phân giải cao, giải thích giới hạn của EVPN-VXLAN/SD-WAN/ZTNA/CAPWAP.
- [ ] Không còn claim "đã kiểm chứng" nào thiếu evidence.
- [ ] Mỗi thành viên giải thích được toàn bộ code/config.

## Bảo mật và thông tin nhạy cảm

- Không đưa secret hay image bản quyền lên Git; che thông tin nhạy cảm trong ảnh chụp.
- `.gitignore` loại trừ credential, log/backup runtime không cần chia sẻ, file tạm công cụ.
