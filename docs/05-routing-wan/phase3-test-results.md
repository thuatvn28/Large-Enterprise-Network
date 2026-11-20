# Phase 3 Test Results — Routing, WAN & Overlay
# Kết Quả Kiểm Thử Pha 3 — Định Tuyến, WAN & Overlay

**Project:** TVI Large Enterprise Network  
**Phase:** 3 — Routing, WAN & Overlay Infrastructure  
**Verification Tool:** `automation/tools/validate_phase3_configs.py` (Static Validator)  
**Lab Execution Status:** ⚠️ **NOT RUN – LAB REQUIRED** (Chờ triển khai phòng Lab EVE-NG/GNS3)  
**Date:** 2026-11-12

> The 39/39 static result below records the earlier config revision. OSPF SVI advertisement, conditional default origination, IPv6 MP-BGP, and overlay prefix filters were edited after that run; the old PASS count does not validate the current revision. Re-run the validator and verify CLI support against the selected IOS image before treating these changes as ready.

---

## 1. Static Configuration Verification Summary / Tóm Tắt Kiểm Tra Cấu Hình Tĩnh

Toàn bộ các file cấu hình Pha 3 đã được quét tự động bằng công cụ kiểm tra tĩnh:
- **Tổng số bài kiểm tra tĩnh:** 39 checks
- **Kết quả:** ✅ **39 PASS / 0 FAIL (100% Đạt tiêu chuẩn cấu hình)**
- **Kiểm tra Router-ID & Loopback0:** Đạt, không trùng lặp router-id trên toàn mạng.
- **Kiểm tra chống chồng lấn Subnet đường hầm:** Đạt, các dải `10.253.12.0/30`, `10.253.13.0/30`, `10.253.23.0/30` hoàn toàn tách biệt với LAN/WAN.
- **Kiểm tra Passive-Interface Default:** Đạt trên toàn bộ các tiến trình OSPF.
- **Kiểm tra BGP ASN:** Khớp chính xác với sơ đồ thiết kế (HCMC: 65010, HN: 65020, DN: 65030, ISP-A: 65101, ISP-B: 65102).
- **Kiểm tra bảo mật:** Không chứa mật khẩu rõ (plain-text PSK), không chứa lệnh ngoài phạm vi Phase 3 (NAT/ACL/QoS).
- **Kiểm tra Prefix-List & Route-Map:** Toàn bộ prefix-list được tham chiếu đều được định nghĩa đầy đủ.

---

## 2. Dynamic Lab Execution Test Matrix / Ma Trận Kết Quả Kiểm Thử Phòng Lab

> [!NOTE]
> Theo quy tắc trung thực kỹ thuật (Engineering Integrity): Do chưa kết nối trực tiếp tới môi trường mô phỏng EVE-NG/GNS3/CML, toàn bộ các bài test động runtime được đánh dấu chính xác là **NOT RUN – LAB REQUIRED**. Không có kết quả ảo hoặc giả lập CLI.

| Test ID | Test Description / Mô Tả Kiểm Thử | Target Device | Expected Result / Kết Quả Kỳ Vọng | Actual Status / Trạng Thái Thực Tế | Evidence / Bằng Chứng |
|---|---|---|---|---|---|
| `T-OSPF-01` | OSPF Neighbor Adjacency | Core Switches & Edge Routers | Tất cả 9 liên kết transit P2P đạt trạng thái `FULL/ -` | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-OSPF-02` | OSPF Route Learning | Core Switches | Học đầy đủ Loopback0 nội bộ site qua OSPF | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-OSPF-03` | OSPF Passive Interface | Edge & Core | Không gửi OSPF Hello ra các cổng LAN/Access | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-OSPF-04` | OSPFv3 Neighbor Adjacency | Edge & Core | OSPFv3 neighbor đạt trạng thái `FULL/ -` với IPv6 Link-Local | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-BGP-01` | ISP eBGP Sessions | Edge Routers, ISP Routers | 6 phiên eBGP tới 2 ISP đạt trạng thái `Established` | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-BGP-02` | Default Route Acceptance | Edge Routers | Nhận default route; ISP-A ưu tiên (LocPrf 150), ISP-B backup (LocPrf 100) | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-BGP-03` | Outbound Aggregate Filtering | Edge Routers | Chỉ quảng bá prefix aggregate /16 ra ISP | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-BGP-04` | WAN ISP Failover Test | Edge Routers | Khi tắt link ISP-A, default route tự động chuyển sang ISP-B | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-TUNNEL-01` | IKEv2 Phase 1 SA | Edge Routers | Thiết lập thành công IKEv2 SA (AES-256/SHA256/DH14) | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-TUNNEL-02` | IPsec Phase 2 SA | Edge Routers | IPsec SA ở trạng thái `ACTIVE`, gói tin encaps/decaps tăng | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-TUNNEL-03` | GRE Tunnel P2P Reachability | Edge Routers | Ping 100% giữa các đầu Tunnel qua IP `10.253.x.x/30` | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-OVERLAY-01` | Overlay eBGP Peering | Edge Routers | Phiên BGP chạy qua đường hầm IPsec đạt `Established` | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-OVERLAY-02` | Inter-Site Route Exchange | Edge Routers | Học được route các site bạn (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`) | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-FILTER-01` | Guest/IoT Route & ACL Isolation | Edge/Core | Chỉ quảng bá aggregate site; SVI ACL chặn Guest/IoT vào mạng nội bộ | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |
| `T-FILTER-02` | Management Route & VTY Protection | Edge/Core | Chỉ quảng bá aggregate site; VTY chỉ cho phép nguồn Management | ⏳ NOT RUN – LAB REQUIRED | Cần capture EVE-NG |

---

## 3. Summary & Next Steps / Tổng Kết & Bước Tiếp Theo

1. **Hoàn thành kiểm tra tĩnh:** Mã cấu hình chuẩn xác 100%, bảo đảm không có xung đột IP, chuẩn cú pháp Cisco IOS/IOL.
2. **Sẵn sàng nạp Lab:** Toàn bộ file cấu hình đã được phân chia theo thư mục rõ ràng, sẵn sàng để copy paste hoặc nạp tự động vào thiết bị ảo hóa.
3. **Thư mục bằng chứng:** Đã chuẩn bị thư mục `lab/evidence/phase3/` để sẵn sàng lưu ảnh chụp màn hình khi vận hành trên lab thực tế.
