# Phase 4 Validation Plan — Security, NAT, QoS & Automation
# Kế Hoạch Kiểm Thử Pha 4 — An Toàn, NAT, QoS & Tự Động Hóa

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Security & Hardening, NAT/PAT, QoS, Automation  
**Total Test Cases:** 20 Tests (`T-SEC-01` to `T-AUTO-05`)
**Scope:** Static Validation, Offline Unit Tests, Dynamic Lab Runtime

---

## 1. Ma Trận Kế Hoạch Kiểm Thử Tổng Hợp

| Test ID | Hạng Mục Kiểm Thử | Thiết Bị Mục Tiêu | Lệnh / Công Cụ Thực Thi | Kết Quả Kỳ Vọng | Trạng Thái Thực Hiện |
|---|---|---|---|---|---|
| `T-SEC-01` | Cô lập mạng Khách (Guest) | SVI VLAN 60 Core | `ping 10.10.0.100` từ Guest | Bị chặn hoàn toàn (Destination unreachable) | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-02` | Chặn Khách vào Quản trị | SVI VLAN 60 Core | `ssh -l admin 10.10.44.2` từ Guest | Bị từ chối kết nối (Connection refused) | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-03` | Khách truy cập Internet | SVI VLAN 60 / Edge | `ping 8.8.8.8` từ Guest | Thông suốt qua NAT overload | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-04` | Cô lập mạng IoT | SVI VLAN 70 Core | `ping 10.10.0.100` từ IoT | Bị chặn hoàn toàn | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-05` | IoT gửi dữ liệu về Server | SVI VLAN 70 Core | Gửi tin MQTT TCP 1883 về Server DC | Kết nối thành công (SYN-ACK) | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-06` | Bảo vệ VTY Quản trị | Core / Edge VTY | SSH từ máy ngoài dải VLAN 99 | Bị ngắt kết nối ngay bởi ACL VTY | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-07` | DHCP Snooping & DAI | Access Switch | Cắm DHCP Server giả mạo trên cổng Untrusted | Gói DHCP Offer bị drop, log cảnh báo | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-08` | Port Security Violation | Access Switch | Cắm thiết bị thứ 3 vào cổng max 2 MAC | Cổng vào trạng thái restrict, đếm vi phạm | ⏳ NOT RUN – LAB REQUIRED |
| `T-SEC-09` | IPv6 Guest/IoT Segmentation | SVI VLAN 60/70 tại cả ba site | Ping từ Guest tới `2001:db8:10::/48`; ping IPv6 từ IoT ra ngoài | Guest bị chặn nội bộ; IoT bị chặn IPv6 routed | ⏳ NOT RUN – LAB REQUIRED |
| `T-NAT-01` | NAT Overload Internet | Edge Router | `show ip nat translations` | Gói tin nguồn private được dịch sang IP WAN | ⏳ NOT RUN – LAB REQUIRED |
| `T-NAT-02` | Chuyển mạch NAT khi đứt ISP | Edge Router | Shutdown cổng ISP-A, kiểm tra NAT | Lưu lượng tự chuyển dịch qua IP của ISP-B | ⏳ NOT RUN – LAB REQUIRED |
| `T-NAT-03` | Miễn trừ NAT cho VPN Overlay | Edge Router | Ping qua Tunnel IPsec (`10.20.0.1`) | Gói tin giữ nguyên IP gốc, không bị NAT | ⏳ NOT RUN – LAB REQUIRED |
| `T-QOS-01` | Gắn nhãn DSCP EF cho Voice | Core SVI / Edge | `show access-lists ACL-QOS-VOICE` | Khớp đúng gói tin Voice, gắn nhãn EF | ⏳ NOT RUN – LAB REQUIRED |
| `T-QOS-02` | Gắn nhãn DSCP AF31 cho Video | Core / Edge | `show policy-map interface` | Class CM-VIDEO tăng bộ đếm | ⏳ NOT RUN – LAB REQUIRED |
| `T-QOS-03` | Hàng đợi ưu tiên WAN LLQ | Edge Router | `show policy-map interface Gi0/1` | Hàng đợi Voice Priority có gói tin đếm | ⏳ NOT RUN – LAB REQUIRED |
| `T-AUTO-01`| Nạp Inventory & Credential | Automation Host | `pytest tests/test_auto_provision.py` | Nạp đúng file YAML, không lộ mật khẩu | ✅ OFFLINE UNIT TEST PASS |
| `T-AUTO-02`| Khởi tạo Baseline & VLANs | Automation Host | `auto_provision.py --dry-run` | Hiển thị đúng kế hoạch nạp không lỗi | ✅ OFFLINE UNIT TEST PASS |
| `T-AUTO-03`| Tính Bất Biến (Idempotency) | Automation Host | Chạy lại lần 2 kịch bản cấu hình | Không sinh cấu hình thừa, không lỗi | ✅ OFFLINE UNIT TEST PASS |
| `T-AUTO-04`| Sao lưu Pre & Post Backup | Automation Host | Kiểm tra thư mục `backups/` | Tệp sao lưu timestamped được tạo đủ | ✅ OFFLINE UNIT TEST PASS |
| `T-AUTO-05`| Xử lý lỗi ngắt kết nối | Automation Host | Giả lập lỗi timeout trên 1 node | Node lỗi bị bỏ qua, các node khác tiếp tục | ✅ OFFLINE UNIT TEST PASS |
