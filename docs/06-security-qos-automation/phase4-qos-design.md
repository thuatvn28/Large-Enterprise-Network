# Phase 4 Quality of Service (QoS) Design & WAN Queuing
# Thiết Kế Chất Lượng Dịch Vụ (QoS) & Xếp Hàng Trên WAN Pha 4

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Quality of Service (QoS)  
**Standards:** Cisco MQC (Modular QoS CLI), RFC 4594, RFC 2598 (Expedited Forwarding), RFC 2597 (Assured Forwarding)  
**Status:** Approved for Implementation

---

## 1. Mục Tiêu & Yêu Cầu Kỹ Thuật

Đáp ứng đầy đủ yêu cầu của Assignment Checklist (Step 8 – Quality of Service):
1. **Thoại IP (Voice RTP):** Phân loại và gắn nhãn **DSCP EF (46)**, đưa vào hàng đợi ưu tiên thấp độ trễ (Low Latency Queueing - LLQ) với trần băng thông kiểm soát (tránh làm chết đói các luồng dữ liệu khác).
2. **Tín hiệu thoại (Voice Signaling):** Phân loại và gắn nhãn **DSCP CS3 (24)** để bảo vệ luồng thiết lập cuộc gọi SIP.
3. **Hội nghị truyền hình & Video (Video Conferencing):** Phân loại và gắn nhãn **DSCP AF31 (26)** với cam kết băng thông tối thiểu (Bandwidth Reservation).
4. **Dữ liệu thông thường (Best Effort):** Gắn nhãn **DSCP Default / 0**, chia sẻ băng thông còn lại.

---

## 2. Bảng Phân Lớp Dịch Vụ & Nhãn QoS (QoS Marking Classes)

| Lớp Lưu Lượng | Ứng Dụng Đại Diện | DSCP Value | Giá Trị Nhị Phân / Thập Phân | Cơ Chế Xử Lý Hàng Đợi (WAN Egress) |
|---|---|---|---|---|
| **VOICE-TRAFFIC** | VoIP RTP Audio (VLAN 50) | `EF` | `46` (`101110`) | `priority percent 20` (LLQ, cam kết độ trễ cực thấp) |
| **VOICE-SIGNAL** | SIP Signaling (UDP/TCP 5060) | `CS3` | `24` (`011000`) | `bandwidth percent 5` |
| **VIDEO-TRAFFIC** | Video Calls / Teams / Zoom | `AF31` | `26` (`011010`) | `bandwidth percent 30` (CBWFQ) |
| **CLASS-DEFAULT** | Web, Email, ERP, File transfer | `default` | `0` (`000000`) | `fair-queue` (Cân bằng tài nguyên còn lại) |

---

## 3. Ranh Giới Tin Cậy & Điểm Thực Thi (Trust Boundaries & Attachment)

```text
  [IP Phone / Softphone]
          | (VLAN 50 / Untrusted Port)
  [Access Switch: Port Gi0/x]  <--- Phân loại & Gắn nhãn DSCP EF (Marking tại Access/SVI)
          | (Trunk 802.1Q - Giữ nguyên nhãn DSCP tin cậy)
  [Core Switch: SVI / L3]
          | (OSPF Transit)
  [Edge Router: Gi0/1 & Gi0/2] <--- Áp dụng Policy Xếp Hàng Egress (LLQ/CBWFQ ra WAN)
```

1. **Phân loại & Gắn nhãn (Classification & Marking):**
   - Thực hiện tại ranh giới Access Switch hoặc L3 SVI của Core Switch đối với dải mạng Voice (`10.x.40.0/23` hoặc `10.x.84.0/23`).
   - Các gói tin từ subnet Voice được set `dscp ef`.
2. **Hàng đợi điều tiết WAN (WAN Egress Queuing Policy):**
   - Áp dụng trên các cổng vật lý hướng ra ISP (`GigabitEthernet0/1`, `GigabitEthernet0/2`) và các cổng Tunnel (`Tunnel12`, `Tunnel13`, `Tunnel23`) của Edge Routers.

---

## 4. Cấu Trúc Cấu Hình MQC Chuẩn Hóa

### 4.1. Định Nghĩa ACL Phân Loại Gói Tin (Classification ACLs)
```text
ip access-list extended ACL-QOS-VOICE
 permit udp 10.0.0.0 0.255.255.255 any range 16384 32767
 permit udp any 10.0.0.0 0.255.255.255 range 16384 32767
 permit ip 10.10.40.0 0.0.1.255 any
 permit ip 10.20.40.0 0.0.1.255 any
 permit ip 10.30.84.0 0.0.1.255 any
!
ip access-list extended ACL-QOS-SIGNAL
 permit tcp any any eq 5060
 permit udp any any eq 5060
 permit tcp any any eq 5061
!
ip access-list extended ACL-QOS-VIDEO
 permit udp any any range 50000 50050
```

### 4.2. Khai Báo Class-Maps
```text
class-map match-any CM-VOICE
 match dscp ef
 match access-group name ACL-QOS-VOICE
!
class-map match-any CM-SIGNAL
 match dscp cs3
 match access-group name ACL-QOS-SIGNAL
!
class-map match-any CM-VIDEO
 match dscp af31
 match access-group name ACL-QOS-VIDEO
```

### 4.3. Khai Báo Policy-Map & Cam Kết Băng Thông
```text
policy-map PM-WAN-EDGE-QOS
 class CM-VOICE
  set dscp ef
  priority percent 20
 !
 class CM-SIGNAL
  set dscp cs3
  bandwidth percent 5
 !
 class CM-VIDEO
  set dscp af31
  bandwidth percent 30
 !
 class class-default
  fair-queue
```

### 4.4. Áp Dụng Lên Cổng WAN Egress
```text
interface GigabitEthernet0/1
 service-policy output PM-WAN-EDGE-QOS
!
interface GigabitEthernet0/2
 service-policy output PM-WAN-EDGE-QOS
```

---

## 5. Giới Hạn Trên Môi Trường Giả Lập & Phương Pháp Xác Minh

> [!NOTE]
> **Giới hạn môi trường ảo (IOL / vIOS):**
> Trong môi trường giả lập EVE-NG/GNS3, các cổng mạng chạy trên socket phần mềm của CPU máy chủ, không có chip chuyển mạch phần cứng ASIC nên không thể tạo ra hiện tượng nghẽn mạch vật lý hoặc đo jitter mili-giây như mạng thật.
> **Phương pháp kiểm chứng trung thực:**
> Kiểm tra bảng đếm gói tin (Packet Counters) qua lệnh `show policy-map interface GigabitEthernet0/1`. Khi lưu lượng mẫu đi qua, bộ đếm gói tin của lớp `CM-VOICE` và `CM-VIDEO` sẽ tăng lên tương ứng, chứng minh cơ chế MQC hoạt động chính xác 100%.
