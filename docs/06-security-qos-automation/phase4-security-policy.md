# Phase 4 Security Policy & Least-Privilege Access Control
# Chính Sách Bảo Mật & Kiểm Soát Truy Cập Đặc Quyền Tối Thiểu Pha 4

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Security & Hardening  
**Target Architecture:** Zero Trust Architecture (ZTA) / Least-Privilege Segmentation  
**Implementation:** Extended ACLs & L2 Switchport Hardening  
**Status:** Approved for Implementation

---

## 1. Phân Vùng Bảo Mật & Quy Tắc Kiểm Soát Luồng Dữ Liệu

Hệ thống được chia thành 7 vùng an ninh (Security Zones) logic, được ánh xạ chính xác với các VLAN và dải IP đã phê duyệt từ Phase 1:

| Tên Vùng (Zone) | Vai Trò & Chức Năng | VLAN Ánh Xạ | Dải IP Đại Diện (HCMC / HN / DN) |
|---|---|---|---|
| **ZONE_CORP** | Người dùng khối văn phòng, lãnh đạo, tài chính, kỹ sư R&D | VLAN 10, 20, 30, 40 | `10.10.0.0/19`, `10.10.48.0/24`, `10.20.0.0/19`, `10.30.64.0/20` |
| **ZONE_GUEST** | Khách vãng lai, nhà thầu ngắn hạn (Internet-only) | VLAN 60 | `10.10.42.0/23`, `10.20.42.0/23`, `10.30.86.0/23` |
| **ZONE_IOT** | Cảm biến, camera giám sát, RFID, kho vận thông minh | VLAN 70 | `10.10.36.0/22`, `10.20.36.0/22`, `10.30.0.0/18` |
| **ZONE_SERVER** | Trung tâm dữ liệu nội bộ, máy chủ ứng dụng, DHCP/DNS | VLAN 80 | `10.10.32.0/22`, `10.20.32.0/22`, `10.30.80.0/22` |
| **ZONE_MGMT** | Quản trị thiết bị mạng, Out-of-band/In-band OAM, Automation | VLAN 99 | `10.10.44.0/24`, `10.20.44.0/24`, `10.30.88.0/24` |
| **ZONE_VOICE** | Điện thoại IP (VoIP SIP/RTP) | VLAN 50 | `10.10.40.0/23`, `10.20.40.0/23`, `10.30.84.0/23` |
| **ZONE_WAN** | Kết nối ra Internet công cộng và đường hầm IPsec | Trực tiếp trên Edge | Các liên kết ISP và Overlay Tunnels |

---

## 2. Ma Trận Chính Sách Kiểm Soát Luồng Dữ Liệu (Least-Privilege Matrix)

```text
+---------------------+-------------------+---------------------+--------+------------------------+
| Nguồn (Source)      | Đích (Destination)| Giao Thức / Dịch Vụ | Hành Động | Điểm Áp Dụng (Point)   |
+---------------------+-------------------+---------------------+--------+------------------------+
| ZONE_GUEST          | ZONE_CORP         | Tất cả              | DENY   | Ingress SVI VLAN 60    |
| ZONE_GUEST          | ZONE_MGMT         | Tất cả              | DENY   | Ingress SVI VLAN 60    |
| ZONE_GUEST          | ZONE_SERVER       | DNS (UDP 53)        | PERMIT | Ingress SVI VLAN 60    |
| ZONE_GUEST          | ZONE_SERVER       | Các dịch vụ khác    | DENY   | Ingress SVI VLAN 60    |
| ZONE_GUEST          | Internet (WAN)    | HTTP, HTTPS, DNS    | PERMIT | NAT Egress tại Edge    |
|---------------------+-------------------+---------------------+--------+------------------------+
| ZONE_IOT            | ZONE_CORP         | Tất cả              | DENY   | Ingress SVI VLAN 70    |
| ZONE_IOT            | ZONE_MGMT         | Tất cả              | DENY   | Ingress SVI VLAN 70    |
| ZONE_IOT            | ZONE_SERVER       | MQTT, HTTPS, CoAP*  | PERMIT | Ingress SVI VLAN 70    |
| ZONE_IOT            | Internet (WAN)    | Tất cả              | DENY   | Egress Edge / SVI 70   |
|---------------------+-------------------+---------------------+--------+------------------------+
| ZONE_CORP           | ZONE_MGMT         | SSH, Telnet, SNMP   | DENY** | Ingress VTY / SVI      |
| ZONE_CORP           | ZONE_SERVER       | Web, DB, Ứng dụng   | PERMIT | Core Inter-VLAN        |
| ZONE_CORP           | Internet (WAN)    | Tất cả              | PERMIT | NAT Egress tại Edge    |
|---------------------+-------------------+---------------------+--------+------------------------+
| ZONE_MGMT           | Tất cả các vùng   | SSH, SNMP, Syslog   | PERMIT | VTY line & Core L3     |
|---------------------+-------------------+---------------------+--------+------------------------+
| ZONE_VOICE          | ZONE_SERVER (PBX) | SIP (5060), RTP     | PERMIT | Ingress SVI VLAN 50    |
| ZONE_VOICE          | Khác              | Tất cả              | DENY   | Ingress SVI VLAN 50    |
|---------------------+-------------------+---------------------+--------+------------------------+
| Internet (WAN)      | Bất kỳ vùng nào   | Unsolicited Inbound | DENY   | Ingress Gi0/1, Gi0/2   |
+---------------------+-------------------+---------------------+--------+------------------------+
* Cần xác nhận chính thức từ ứng dụng IoT doanh nghiệp (NEEDS CONFIRMATION).
** Chỉ cho phép quản trị thiết bị từ địa chỉ IP của Jump Host / Automation Host thuộc VLAN 99.
```

---

## 3. Danh Sách & Cấu Trúc Các Access Control Lists (ACLs)

### 3.1. `ACL-GUEST-IN` (Áp dụng Ingress trên SVI VLAN 60)
Chặn toàn bộ truy cập vào mạng nội bộ doanh nghiệp (`10.0.0.0/8`), chỉ cho phép nhận DHCP (`UDP 67/68`), truy vấn DNS (`UDP/TCP 53`), và đi ra ngoài Internet.
```text
ip access-list extended ACL-GUEST-IN
 permit udp any any eq bootps
 permit udp any any eq domain
 permit tcp any any eq domain
 deny   ip any 10.0.0.0 0.255.255.255
 permit ip any any
```

### 3.2. `ACL-IOT-IN` (Áp dụng Ingress trên SVI VLAN 70)
Chặn thiết bị IoT kết nối vào mạng nhân viên Corporate, mạng Quản trị Management và cấm đi ra Internet trực tiếp. Chỉ cho phép gửi dữ liệu telemetry về máy chủ Data Center Server (VLAN 80).
```text
ip access-list extended ACL-IOT-IN
 permit udp any any eq bootps
 permit udp any host 10.10.32.11 eq domain
 permit tcp any 10.10.32.0 0.0.3.255 eq 1883
 permit tcp any 10.10.32.0 0.0.3.255 eq 8883
 permit tcp any 10.10.32.0 0.0.3.255 eq 443
 deny   ip any 10.0.0.0 0.255.255.255
 deny   ip any any
```

Do mạng chạy dual-stack, các core của cả ba site còn gắn `TVI-GUEST-V6-IN` và `TVI-IOT-V6-IN` vào cùng hai SVI bằng `ipv6 traffic-filter`. Guest bị chặn tới dải nội bộ `2001:db8::/32` rồi được phép đi Internet; IoT chỉ giữ ICMPv6 cần cho Neighbor Discovery/PMTUD và DHCPv6, sau đó chặn IPv6 còn lại.

### 3.3. `ACL-MGMT-PROTECT` (Áp dụng trên các đường VTY 0 4 và VTY 5 15)
Chỉ cho phép kết nối SSH từ dải Management VLAN 99 và máy chủ Automation (`10.10.44.100`, `10.10.44.0/24`, `10.20.44.0/24`, `10.30.88.0/24`).
```text
ip access-list standard ACL-MGMT-PROTECT
 permit 10.10.44.0 0.0.0.255
 permit 10.20.44.0 0.0.0.255
 permit 10.30.88.0 0.0.0.255
 deny   any
```

### 3.4. `ACL-WAN-INSPECT` (Áp dụng Ingress trên các cổng ISP Gi0/1, Gi0/2)
Chặn toàn bộ các gói tin giả mạo IP nguồn (Anti-Spoofing: RFC 1918, RFC 2827), chặn các kết nối unsolicited khởi xướng từ ngoài vào mạng nội bộ.

---

## 4. Chính Sách Gia Cố Chuyển Mạch Lớp 2 (Layer 2 Hardening)

1. **DHCP Snooping:**
   - Kích hoạt toàn cục: `ip dhcp snooping`.
   - Áp dụng trên các VLAN người dùng: `ip dhcp snooping vlan 10,20,30,40,50,60,70`.
   - Cổng tin cậy (`ip dhcp snooping trust`): Chỉ đặt trên các cổng Uplink Trunk nối về Core Switch và cổng nối trực tiếp máy chủ DHCP. Cổng Access người dùng mặc định là **Untrusted**.
2. **Dynamic ARP Inspection (DAI):**
   - Kích hoạt: `ip arp inspection vlan 10,20,30,40,50,60,70`.
   - Cổng Uplink được đặt `ip arp inspection trust`.
   - Chống tấn công Man-in-the-Middle (ARP Poisoning).
3. **Port Security:**
   - Áp dụng trên các cổng Access Switch:
     ```text
     switchport mode access
     switchport port-security
     switchport port-security maximum 2
     switchport port-security violation restrict
     switchport port-security mac-address sticky
     ```
4. **BPDU Guard & PortFast:**
   - Bảo vệ chống loop khi người dùng cắm switch cá nhân: `spanning-tree portfast`, `spanning-tree bpduguard enable`.
5. **Cổng Không Sử Dụng (Blackhole Hardening):**
   - Tất cả các cổng chưa dùng được chuyển vào `VLAN 999` và đặt lệnh `shutdown`.
