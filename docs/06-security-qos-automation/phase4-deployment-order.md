# Phase 4 Deployment Order & Step-by-Step Staged Execution
# Thứ Tự Triển Khai & Quy Trình Từng Bước Pha 4

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Security, NAT, QoS & Automation Deployment  
**Status:** Approved for Implementation

---

## 1. Trình Tự Triển Khai Theo Từng Giai Đoạn (Staged Deployment)

> [!WARNING]
> Không bao giờ áp dụng đồng thời tất cả các chính sách an ninh cùng một lúc. Việc triển khai phải tuân theo 6 giai đoạn tuần tự để đảm bảo luôn duy trì kênh quản trị Out-of-band hoặc Console dự phòng, tránh bị cô lập thiết bị (Lockout).

```mermaid
flowchart TD
    G1["Giai đoạn 1: Pre-Checks & Full Baseline Backup"] --> G2["Giai đoạn 2: L2 Switchport Hardening (DHCP Snooping / DAI / Port-Sec)"]
    G2 --> G3["Giai đoạn 3: Phân Tách Vùng L3 & ACLs (Guest / IoT / Mgmt)"]
    G3 --> G4["Giai đoạn 4: Cấu Hình Dual-ISP NAT/PAT & Kiểm Tra VPN Exemption"]
    G4 --> G5["Giai đoạn 5: Cấu Hình QoS MQC Marking & WAN Egress Queuing"]
    G5 --> G6["Giai đoạn 6: Tự Động Hóa Vận Hành (Python Netmiko Dry-run & Fleet)"]
```

---

### Giai Đoạn 1: Pre-Checks & Full Baseline Backup
- **Thiết bị:** Toàn bộ 16 thiết bị trong danh bạ.
- **Hành động:** Chụp ảnh snapshot của máy ảo trong EVE-NG/GNS3. Lưu cấu hình `copy running-config startup-config`.
- **Kiểm tra kênh quản trị:** Xác nhận truy cập console và SSH từ dải Management VLAN 99 hoạt động bình thường.

---

### Giai Đoạn 2: Layer 2 Switchport Hardening (Access Switches)
- **Thiết bị:** `HCMC-ACC-SW01`, `HANOI-ACC-SW01`, `DANANG-ACC-SW01`.
- **Hành động:**
  1. Kích hoạt `ip dhcp snooping`, khai báo VLANs và cấu hình cổng tin cậy `ip dhcp snooping trust` trên các cổng Uplink Trunk nối về Core Switch.
  2. Kích hoạt `ip arp inspection vlan ...` với uplink trust.
  3. Áp dụng `port-security` trên các cổng kết nối người dùng/endpoint.
  4. Xác nhận các cổng chưa dùng đã đưa vào VLAN 999 và `shutdown`.
- **Rollback:** `no ip dhcp snooping`, `no ip arp inspection vlan ...`, `default interface ...`.

---

### Giai Đoạn 3: Layer 3 Inter-VLAN Access Control Lists (Core & Edge)
- **Thiết bị:** `HCMC-CORE-SW01/02`, `HANOI-CORE-SW01/02`, `DANANG-CORE-SW01/02`.
- **Hành động:**
  1. Áp dụng `ACL-MGMT-PROTECT` trên các đường `line vty 0 4` và `line vty 5 15` để khóa quyền truy cập quản trị.
  2. Áp dụng `ACL-GUEST-IN` và `TVI-GUEST-V6-IN` theo chiều `in` trên SVI VLAN 60: Guest bị chặn tới mạng nội bộ qua IPv4/IPv6 và chỉ đi Internet.
  3. Áp dụng `ACL-IOT-IN` và `TVI-IOT-V6-IN` theo chiều `in` trên SVI VLAN 70: IoT chỉ gửi telemetry được phép qua IPv4; IPv6 routed bị chặn ngoài Neighbor Discovery/PMTUD.
- **Rollback:** Trên interface SVI: `no ip access-group ACL-GUEST-IN in`, `no ip access-group ACL-IOT-IN in`.

---

### Giai Đoạn 4: Internet Edge NAT/PAT & VPN Bypass Verification
- **Thiết bị:** `HCMC-EDGE-RTR01`, `HANOI-EDGE-RTR01`, `DANANG-EDGE-RTR01`.
- **Hành động:**
  1. Gán `ip nat inside` trên cổng nối Core Switch (`Gi0/0`, `Gi0/3`).
  2. Gán `ip nat outside` trên các cổng ISP (`Gi0/1`, `Gi0/2`).
  3. Nạp `ACL-NAT-PERMIT` và route-maps `RM-NAT-ISP-A`, `RM-NAT-ISP-B`.
  4. Kích hoạt lệnh `ip nat inside source route-map ... overload`.
  5. **Kiểm tra bắt buộc:** Ping giữa các chi nhánh qua đường hầm IPsec để đảm bảo lưu lượng VPN không bị NAT và vẫn thông suốt 100%.
- **Rollback:** `no ip nat inside source route-map ... overload`, gỡ `ip nat inside/outside` khỏi các interface.

---

### Giai Đoạn 5: QoS Marking & WAN Queuing Deployment
- **Thiết bị:** Core Switches (Marking) và Edge Routers (Queuing).
- **Hành động:**
  1. Khai báo ACLs phân loại `ACL-QOS-VOICE`, `ACL-QOS-SIGNAL`, `ACL-QOS-VIDEO`.
  2. Khai báo Class-maps và Policy-map `PM-WAN-EDGE-QOS`.
  3. Áp dụng `service-policy output PM-WAN-EDGE-QOS` lên các cổng WAN `Gi0/1`, `Gi0/2`.
- **Rollback:** `no service-policy output PM-WAN-EDGE-QOS` trên các interface.

---

### Giai Đoạn 6: Network Automation Fleet Execution
- **Thiết bị:** Máy chủ quản trị Automation kết nối qua mạng Management.
- **Hành động:**
  1. Chạy bộ Unit test offline: `pytest automation/tests/test_auto_provision.py`.
  2. Chạy script ở chế độ thử nghiệm an toàn: `python automation/scripts/auto_provision.py --dry-run`.
  3. Chạy script trực tiếp trên 1 switch thử nghiệm trước, sau đó triển khai toàn bộ fleet.
  4. Kiểm tra thư mục `automation/backups/` và file log `automation/logs/provisioning.log`.
