# Kế Hoạch Kiểm Thử và Xác Minh Giai Đoạn 2 (Phase 2 Test Plan)

**Mục tiêu:** Xác minh sự hoạt động chính xác của hạ tầng Layer 2, dự phòng cổng mặc định HSRPv2, và khả năng cấp phát IP tập trung trước khi chuyển sang định tuyến OSPF/BGP.

---

## 1. Ma Trận Các Bài Kiểm Thử Bắt Buộc (Phase 2 Test Cases)

| Test ID | Hạng mục kiểm tra | Thiết bị thực hiện | Lệnh / Thao tác kiểm chứng | Kết quả kỳ vọng (Expected Result) |
|---|---|---|---|---|
| **T-L2-01** | Kiểm tra danh mục VLAN | Mọi Switch | `show vlan brief` | Toàn bộ 10 VLAN được khai báo đúng ID và tên chuẩn trên mọi node. |
| **T-L2-02** | Kiểm tra đường Trunk 802.1Q | Core & Access Switches | `show interfaces trunk` | Các cổng trunk Gi0/3, Po1 ở trạng thái trunking, chỉ mang các VLAN được phép. |
| **T-L2-03** | Kiểm tra LACP EtherChannel | Core Switches | `show etherchannel summary` | Port-Channel 1 mang cờ `(SU)` (Layer 2, in-use), các cổng Gi0/1, Gi0/2 mang cờ `(P)` (bundled in port-channel). |
| **T-L2-04** | Kiểm tra phân bổ Root STP | Core Switches | `show spanning-tree root`<br>`show spanning-tree vlan <id>` | Core 1 là Root cho VLAN phân công; Core 2 là Root cho các VLAN còn lại; không có lỗi loop. |
| **T-L2-05** | Kiểm tra cô lập cổng thừa | Access Switches | `show interfaces status`<br>`show vlan brief` | Toàn bộ các cổng không dùng nằm trong VLAN 999 và ở trạng thái `administratively down`. |
| **T-L3-01** | Kiểm tra địa chỉ IPv4 SVIs | Core Switches | `show ip interface brief` | Toàn bộ các SVI mang đúng IP vật lý `.2` hoặc `.3`, trạng thái `Up/Up`. |
| **T-L3-02** | Kiểm tra địa chỉ IPv6 SVIs | Core Switches | `show ipv6 interface brief` | Toàn bộ các SVI mang đúng IPv6 Global Unicast `::2` hoặc `::3`, trạng thái `Up/Up`. |
| **T-FHRP-01**| Kiểm tra trạng thái HSRPv2 | Core Switches | `show standby brief` | Core 1 ở trạng thái `Active` (pri 110), Core 2 ở trạng thái `Standby` (pri 100), Virtual IP hiển thị chính xác `.1`. |
| **T-FHRP-02**| Kiểm tra chuyển đổi dự phòng HSRP | Core Switches | `shutdown` cổng Core 1<br>`show standby brief` trên Core 2 | Core 2 chuyển ngay sang trạng thái `Active`. Client không bị mất kết nối default gateway. Khi Core 1 up, nó chiếm lại quyền (Preempt). |
| **T-DHCP-01**| Cấp IP động nội bộ HQ | HQ Client & Server | `show ip dhcp binding`<br>`ip dhcp` trên client | Client nhận đúng IP trong dải `.100 - .254`, subnet mask, gateway `.1`, DNS `10.10.32.11`. |
| **T-DHCP-02**| Cấp IP qua DHCP Relay Branch | Branch Client & Core SW | Bắt gói DHCP request trên link Core<br>`ip dhcp` trên Branch client | Client tại Hanoi và Da Nang nhận IP từ HQ DHCP server thông qua `ip helper-address 10.10.32.10`. |
| **T-DNS-01** | Phân giải tên miền nội bộ | Client nodes | `nslookup dc.tvi.internal`<br>`ping 10.10.32.11` | Client phân giải thành công IP máy chủ DNS và ping thông suốt. |
| **T-IP-01**  | Kiểm tra kết nối gateway cục bộ | Endpoints | `ping <Virtual_GW_IP>` | Client ping thành công tới gateway ảo `.1` trong cùng VLAN với độ trễ < 2ms. |
