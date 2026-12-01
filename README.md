# Assignment 2 — Large Enterprise Network Design & Implementation

Repository thiết kế, mô phỏng, cấu hình, tự động hóa và kiểm chứng hạ tầng mạng doanh nghiệp đa địa điểm cho **TechViet Innovations (TVI)** — môn **Mạng máy tính (CO3093)**, Trường Đại học Bách khoa – ĐHQG TP.HCM:
- **TP. Hồ Chí Minh (HQ & Data Center):** 2.000+ người dùng, Spine–Leaf L3 Fabric, dịch vụ tập trung DHCP/DNS/NTP (`AS 65010`).
- **Hà Nội (R&D & AI Campus):** 1.500+ kỹ sư, cụm tính toán `SERVER_AI` (`AS 65020`).
- **Đà Nẵng (Logistics & Smart Warehouse):** 500+ nhân sự, 16.000+ đầu cuối IoT/AGV/RFID, máy chủ `SERVER_WMS` (`AS 65030`).

**Nhóm thực hiện:** Trần Minh Thuật (2413393) · Trần Quốc Trung (2413715) · Võ Lưu Thiên Phú (2412693)  
**Giảng viên hướng dẫn:** TS. Nguyễn Lê Duy Lai

---

## 1. Trạng thái hiện tại (cập nhật 2026-12-01)

| Hạng mục | Trạng thái | Chi tiết kiểm định |
|---|---|---|
| **Phase 0 – Yêu cầu & Ma trận giao thức** | ✅ Hoàn tất | `docs/01-requirement-analysis/` |
| **Phase 1 – Kiến trúc, Topology, IP/VLAN** | ✅ PASS | `validate_ip_plan.py`: **46 dải IPv4 + 6 khối IPv6**, 0% chồng lấn; bảng tính `.xlsx` & sơ đồ `.drawio`/`.svg`/`.png` |
| **Phase 2 – L2, LACP, Rapid-PVST+, HSRPv2, DHCP** | ✅ PASS | `validate_phase2_configs.py`: 100% PASS; HSRPv2 tách Group `V` (IPv4) / `100+V` (IPv6) + `Track 10`; chuẩn cổng `vIOS-L2` 4×4 |
| **Phase 3 – OSPFv2/v3, Dual-ISP eBGP, GRE/IPsec** | ✅ PASS | `validate_phase3_configs.py`: **63/63 PASS**; OSPF P2P đối xứng, IPv6 `/127` RFC 6164, 6 hầm GRE/IPsec kép qua ISP-A/ISP-B + IXP |
| **Phase 4 – Security, NAT/PAT, QoS, Automation** | ✅ PASS | `validate_phase4_configs.py`: **60/60 PASS**; ACL Guest/IoT mở HSRPv2 multicast (`224.0.0.102:1985` / `ff02::66:2029`); 0 hardcoded secret trên 55 file `.cfg`; **6/6** unit tests PASS |
| **Lab GNS3 (`TVI-Lab.gns3`)** | ✅ 20 node / 32 link | 17 bộ `startup-config` hợp nhất (`configurations/consolidated-startup-configs/`), 3 VPCS client, nạp tự động qua `bootstrap_gns3_consoles.py` |
| **Evidence CLI sống (`evidence/`)** | ✅ 11 file capture thật | Đã có capture thật từ GNS3: eBGP `LocPrf 150/100`, 4/6 tunnel UP-ACTIVE, LACP `Po1(SU)`, HSRPv2, DHCP HQ, **DNS xuyên WAN từ Hà Nội/Đà Nẵng (`10`)**, **QoS live `CM-VOICE` 119 gói / `CM-SIGNAL` 40 gói (`07`)**, **WAN Failover trước/sau (`08`)**, **Core HSRP Failover 3 giai đoạn (`09`)** |
| **Báo cáo kỹ thuật (PDF)** | ✅ Đủ chuẩn nộp | [report.pdf](docs/report/report.pdf) (**32 trang**, biên dịch từ [report.tex](docs/report/report.tex), 16/16 trích dẫn, mô hình Availability 99,99%, Sequence Diagram & 8 khối CLI evidence) |

> **Nguyên tắc trung thực kỹ thuật:** Báo cáo và README tách bạch rõ kiểm toán tĩnh (`validate_phase*.py`), unit test offline (`test_auto_provision.py`), và bằng chứng chạy thật trên GNS3 (`evidence/`). Một số công nghệ vượt giới hạn giả lập Cisco vIOS 15.x (**EVPN-VXLAN, SD-WAN, ZTNA/SASE, NGFW/802.1X, WLC/CAPWAP, backbone 10/40G**) được trình bày rõ trong **Mục 12 (Gap Analysis & Lộ trình 2030)** của báo cáo.

---

## 2. Cấu trúc repository

```text
Large-Enterprise-Network/
├── README.md
├── .env.example                           # Mẫu biến môi trường (không chứa mật khẩu thật)
├── docs/
│   ├── 01-requirement-analysis/           # Yêu cầu & ma trận tương thích giao thức
│   ├── 02-network-design/                 # Kiến trúc & sơ đồ Logical/Physical (.drawio/.svg/.png)
│   ├── 03-ip-addressing/                  # VLAN allocation, ipv4-subnetting.xlsx, ipv6-addressing.xlsx
│   ├── 04-layer2-ip-services/             # Tài liệu triển khai & kiểm định Phase 2
│   ├── 05-routing-wan/                    # Tài liệu triển khai & kiểm định Phase 3
│   ├── 06-security-qos-automation/        # Tài liệu triển khai & kiểm định Phase 4
│   └── report/                            # report.tex, report.pdf (chính thức), image/, hướng dẫn mô phỏng
├── lab/
│   ├── gns3/project-files/TVI-Lab/        # TVI-Lab.gns3 (20 node, 32 link)
│   └── topology/                          # device-inventory.md
├── configurations/
│   ├── consolidated-startup-configs/      # 17 startup-config hợp nhất (HQ/Hanoi/DaNang/ISP)
│   ├── hq-hcmc/                           # Cấu hình phân pha HQ (core, access, distribution, wan)
│   ├── branch-hanoi/                      # Cấu hình phân pha Hà Nội
│   ├── branch-danang/                     # Cấu hình phân pha Đà Nẵng
│   ├── isp/                               # ISP-A (AS 65101) & ISP-B (AS 65102)
│   └── shared/services/                   # central-dhcp-services.cfg (DHCP/DNS/NTP)
├── automation/
│   ├── inventory/inventory.yaml           # Danh bạ 14 thiết bị mạng (0 mật khẩu plaintext)
│   ├── playbooks/vlan_payload.yaml        # Payload VLAN & baseline chuẩn hóa
│   ├── scripts/                           # auto_provision.py, backup_configs.py, bootstrap_gns3_consoles.py, collect_evidence.py
│   ├── dashboard/                         # TVI NOC Dashboard tương tác (run_dashboard.py, index.html)
│   ├── tools/                             # 4 static validators (validate_ip_plan, validate_phase2..4)
│   ├── tests/                             # test_auto_provision.py (6 offline unit tests)
│   ├── backups/ & logs/                   # Bản sao lưu & automation.log (bị ignore khi commit)
│   └── requirements.txt
├── testing/                               # TVI Lab Test Suite (30 kịch bản, 6 phân hệ)
└── evidence/                              # 11 file CLI evidence sống (verification/ & failover/)
```

---

## 3. Hướng dẫn cài đặt & chạy kiểm thử

### 3.1. Cài đặt môi trường Python (Python 3.10+)
```powershell
cd d:\Large-Enterprise-Network
pip install -r automation/requirements.txt
$env:PYTHONIOENCODING='utf-8'
```

### 3.2. Chạy toàn bộ Static Validators & Unit Tests (không cần bật GNS3)
```powershell
python automation/tools/validate_ip_plan.py
python automation/tools/validate_phase2_configs.py
python automation/tools/validate_phase3_configs.py
python automation/tools/validate_phase4_configs.py
python -m unittest automation/tests/test_auto_provision.py -v
```

### 3.3. Chạy Bộ 30 Kịch Bản Kiểm Thử (`TVI Lab Test Suite`)
```powershell
python testing/run_all_lab_tests.py
```
Xem chi tiết 30 test case trong [testing/README.md](testing/README.md). Khi GNS3 mở cổng console `5000–5032`, bộ test tự chuyển sang chế độ `LIVE`; khi GNS3 đóng, bộ test đối chiếu file capture tại `evidence/` và cấu hình tại `configurations/`.

### 3.4. Chạy Web NOC Dashboard (mô phỏng tương tác offline)
```powershell
python automation/dashboard/run_dashboard.py
```
Server tự bind `127.0.0.1:8080` (tự động fallback sang `8081`/`8888`/`3000` nếu cổng `8080` bận) và mở trình duyệt tại `http://localhost:<port>/index.html`.

### 3.5. Chạy Automation Provisioning & Backup (Step 9)
Tạo biến môi trường dựa theo [.env.example](.env.example) (hoặc nhập ẩn qua `getpass()`):
```powershell
# Chế độ lập kế hoạch an toàn (Dry-run trên 14 thiết bị)
python automation/scripts/auto_provision.py --dry-run

# Chạy thực tế qua SSH (cần kết nối tới mạng quản trị VLAN 99 / Loopback0)
python automation/scripts/auto_provision.py
python automation/scripts/backup_configs.py
```

### 3.6. Khởi chạy Lab GNS3 & Thu thập Evidence
1. Mở `lab/gns3/project-files/TVI-Lab/TVI-Lab.gns3` trong GNS3 2.2+ và khởi động 20 node theo đợt (ISP → Edge → Core → Access/DC/SRV01 → 3 VPCS).
2. Nạp 17 `startup-config` tự động (nếu NVRAM trống) và thu thập evidence:
   ```powershell
   python automation/scripts/bootstrap_gns3_consoles.py
   python automation/scripts/collect_evidence.py
   ```
Xem hướng dẫn chi tiết tại [docs/report/HUONG_DAN_CHAY_MO_PHONG.md](docs/report/HUONG_DAN_CHAY_MO_PHONG.md).

---

## 4. Cấu trúc gói nộp bài (Pre-Submission Checklist)

Khi đóng gói file `.zip` nộp bài theo yêu cầu đề bài:

```text
TVI_Project_GroupXX/
├── Report/
│   └── TVI_Technical_Explanation_Report.pdf    # Copy từ docs/report/report.pdf
├── Configurations/
│   ├── HQ_Startup_Configs/                     # Từ configurations/consolidated-startup-configs/
│   ├── Hanoi_Startup_Configs/
│   └── DaNang_Startup_Configs/
└── Automation/
    ├── inventory.yaml
    ├── auto_provision.py
    └── backups/
```

---

## 5. Quy ước Bảo mật & Git
- Tuyệt đối không commit mật khẩu, khóa riêng, PSK thật, hoặc image Cisco lên Git.
- Toàn bộ secret trong cấu hình sử dụng placeholder `<SECRET_REPLACE_WITH_ENV_VAR>` / `<PSK_REPLACE_WITH_ENV_VAR>` và được thay thế tại thời điểm nạp qua biến môi trường.
- `.gitignore` tự động loại trừ `.env`, file backup/log runtime, file ảnh VM GNS3 và các file build tạm của LaTeX (`*.aux`, `*.toc`, `*.out`, `*.synctex.gz`, ...).
