# HƯỚNG DẪN KHỞI CHẠY LAB GNS3 & WEB DASHBOARD GIÁM SÁT MẠNG (TVI ENTERPRISE)

Tài liệu này hướng dẫn chi tiết quy trình khởi động mô phỏng phòng Lab GNS3 (17 thiết bị) và khởi chạy trung tâm điều hành giám sát mạng **TVI Enterprise NOC Dashboard**.

---

## 1. YÊU CẦU MÔI TRƯỜNG (PREREQUISITES)
- **Hệ điều hành:** Windows 10/11
- **Phần mềm giả lập:** GNS3 phiên bản 2.2+ (Đã cài Cisco vIOS & vIOS-L2 Appliance)
- **Môi trường Python:** Python 3.10+ (Đã cài sẵn trong hệ thống)
- **Trình duyệt Web:** Google Chrome, Microsoft Edge, Firefox

---

## 2. QUY TRÌNH KHỞI ĐỘNG PHÒNG LAB GNS3

1. Mở phần mềm **GNS3**.
2. Chọn `File -> Open Project...` và điều hướng mở file topology:
   ```text
   lab/gns3/project-files/TVI-Lab/TVI-Lab.gns3
   ```
3. Trên thanh công cụ của GNS3, nhấn nút **Start / Play** (biểu tượng tam giác màu xanh) để khởi động topology 17 node:
   - **2 Router ISP:** `ISP-A-RTR01`, `ISP-B-RTR01`
   - **3 WAN Edge Routers:** `HCMC-EDGE-RTR01`, `HANOI-EDGE-RTR01`, `DANANG-EDGE-RTR01`
   - **6 Core Switches L3:** Core 01/02 tại TP.HCM, Hà Nội và Đà Nẵng
   - **3 Access Switches L2:** Access 01 tại 3 chi nhánh
   - **2 Data Center Switches:** `HCMC-DC-SPINE01`, `HCMC-DC-LEAF01`
   - **1 VPCS test endpoint:** node đang có nhãn `HQ-SERVICES-SRV01`; đây **không phải** DHCP/DNS server.
4. Đợi khoảng 1 - 2 phút để hệ thống router/switch boot hoàn tất và các tiến trình định tuyến (eBGP, OSPF, HSRP, IPsec) hội tụ đầy đủ.

> **Giới hạn cần xử lý trước demo:** GNS3 project hiện không có service VM chạy DHCP/DNS. Cấu hình trong `configurations/shared/services/central-dhcp-services.cfg` là mẫu Cisco IOS, không thể nạp lên VPCS. Không trình bày DHCP/DNS/relay là hoạt động cho đến khi thêm service node phù hợp và xác minh lease/query từ client.

---

## 3. KHỞI CHẠY WEB DASHBOARD GIÁM SÁT (TVI NOC DASHBOARD)

Dashboard dùng giao diện sáng, chạy 100% Offline (không phụ thuộc kết nối Internet), gồm các tab tra cứu trạng thái và một tab riêng cho Topology Map tương tác.

### Cách 1: Chạy bằng dòng lệnh (Terminal / PowerShell)
Mở cửa sổ PowerShell hoặc Command Prompt tại thư mục gốc của dự án và chạy lệnh:

```powershell
python automation/dashboard/run_dashboard.py
```
*(Hoặc dùng đường dẫn Python đầy đủ nếu máy tính có nhiều bản Python):*
```powershell
& "C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe" "automation/dashboard/run_dashboard.py"
```

Trình duyệt mặc định sẽ tự động mở trang:
```text
http://localhost:8080/index.html
```

### Cách 2: Mở trực tiếp file HTML (Không cần bật server Python)
Bạn có thể click đúp chuột trực tiếp vào file:
```text
automation/dashboard/index.html
```
Giao diện Dashboard vẫn hoạt động đầy đủ tính năng tương tác kéo thả và zoom sơ đồ mạng trong tab Topology.

---

## 4. CÁC TÍNH NĂNG TRÊN NOC DASHBOARD

- **Interactive Topology Map (HTML5 Canvas):**
  - **Kéo thả chuột:** Di chuyển sơ đồ tự do.
  - **Cuộn chuột (Scroll wheel):** Phóng to / Thu nhỏ mạng lưới.
  - **Di chuột (Hover):** Phát sáng node và hiển thị chi tiết vai trò, ASN, cấu hình HSRP/LACP, IP.
  - **Nhận diện trực quan:** Các đường IPsec VTI hiển thị dạng nét đứt phát sáng xanh lá, liên kết gộp kênh LACP `Po1` hiển thị nét đôi đậm.
- **KPI Summary:** Các chỉ số mô phỏng (17 node, tunnels, BGP peers); đây không phải trạng thái online hoặc telemetry trực tiếp.
- **BGP & IPsec Matrix:** Bảng trạng thái Local-Preference và các đường hầm VPN liên site.
- **HSRPv2 Matrix:** Ma trận phân chia VLAN Active/Standby giữa các Core Switch.
- **IP SLA & EEM Failover:** Dashboard minh họa kịch bản mô phỏng. Timer trong cấu hình cho phép ước lượng detection; thời gian hội tụ 9–12 giây chưa được đo trên lab.
- **VLAN & Subnet Explorer:** Tra cứu 34 dải subnet theo từng khu vực TP.HCM, Hà Nội, Đà Nẵng.
- **Test Results:** Không tuyên bố kết quả **30/30 PASS**. Runner mặc định là offline audit; evidence cũ chưa nhất quán nên một số kiểm tra chủ động thất bại cho đến khi thu output mới từ lab. Xem [`testing/README.md`](../../testing/README.md).

---

## 5. CÁC LỆNH TỰ ĐỘNG HÓA HỖ TRỢ (SCRIPTS REFERENCE)

Thiết lập biến môi trường xác thực trước khi chạy live (tuyệt đối không hardcode mật khẩu trong code):
```powershell
$env:TVI_NET_USER="admin"
$env:TVI_NET_PASS="<lab_password>"
```

- **Thu thập bằng chứng kiểm thử trực tiếp từ GNS3:**
  ```powershell
  python automation/scripts/collect_evidence.py
  ```
- **Nạp cấu hình tính năng nâng cao IP SLA & EEM:**
  ```powershell
  python automation/scripts/provision_ipsla.py
  ```
- **Kiểm tra trạng thái IP SLA:**
  ```powershell
  python automation/scripts/verify_ipsla.py
  ```
- **Chạy đẩy baseline & VLAN (thêm `--dry-run` để kiểm thử an toàn):**
  ```powershell
  python automation/scripts/auto_provision.py --dry-run
  ```
