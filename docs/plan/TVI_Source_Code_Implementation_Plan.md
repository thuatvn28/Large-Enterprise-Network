# Kế Hoạch Triển Khai Source Code Hiệu Quả — Dự Án Mạng Doanh Nghiệp TVI

Tài liệu này tổng hợp kết quả khảo sát hiện trạng repository và đề xuất kiến trúc làm **source code hiệu quả theo hướng Network-as-Code (Single Source of Truth)** dựa trên [TVI_Network_Design_Implementation_Brief.md](./TVI_Network_Design_Implementation_Brief.md) và [README.md](../../README.md).

---

## 1. Đánh giá hiện trạng Repository (Phase 0 Reconnaissance)

Qua kiểm tra toàn bộ cây thư mục repository:

- **Các file đã có nội dung:**
  - [TVI_Network_Design_Implementation_Brief.md](./TVI_Network_Design_Implementation_Brief.md): Bản đặc tả chi tiết yêu cầu đề bài, kiến trúc đề xuất (HQ TP.HCM, R&D Hà Nội, Logistics Đà Nẵng), quy hoạch IPv4/IPv6, VLAN, 10 bước rubric, ma trận 22 test cases (`T01–T22`), và các ràng buộc chất lượng.
  - [README.md](../../README.md): Quy định cấu trúc thư mục chuẩn của nhóm và phân công rõ cho 3 thành viên.
  - [.gitignore](../../.gitignore): Đã cấu hình loại trừ `.env`, khóa bí mật (`*.pem`, `*.key`), `.venv/`, và runtime logs/backups.
- **Các file đang rỗng (`0 byte` placeholder):**
  - Toàn bộ tài liệu trong `docs/01-requirement-analysis/`, `docs/02-network-design/`, `docs/03-ip-addressing/` (kể cả [ipv4-subnetting.xlsx](../03-ip-addressing/ipv4-subnetting.xlsx), [ipv6-addressing.xlsx](../03-ip-addressing/ipv6-addressing.xlsx), `.drawio`), [device-inventory.md](../../lab/topology/device-inventory.md), [inventory.yaml](../../automation/inventory/inventory.yaml), [auto_provision.py](../../automation/scripts/auto_provision.py), [backup_configs.py](../../automation/scripts/backup_configs.py), và [deploy_baseline.yml](../../automation/playbooks/deploy_baseline.yml).

> [!IMPORTANT]
> **Nguyên tắc bảo toàn cấu trúc Repo:** Theo Mục 8 & Mục 10 của Brief, chúng ta **giữ nguyên cấu trúc thư mục hiện có trong `README.md`** (`configurations/`, `docs/01..03/`, `testing/`, `automation/`, `evidence/`) thay vì tạo thư mục trùng lặp (`configs/`, `ip-plan/`, `tests/`), giúp 3 thành viên làm việc song song trên Git không bị xung đột đường dẫn.

---

## 2. Tư duy Cốt lõi: Làm Source Code Hiệu Quả với "Network-as-Code"

Với hệ thống gồm **3 site + 2 ISP (~15–20 nodes, hàng chục VLAN/SVI/link P2P/tunnel)**, nếu viết tay rời rạc từng file `.cfg`, bảng `.xlsx`, sơ đồ `.drawio` và `inventory.yaml`, nhóm sẽ rất dễ gặp lỗi: **lệch IP giữa hai đầu dây, sai wildcard mask OSPF, trùng subnet, cấu hình lệch với báo cáo**.

Giải pháp hiệu quả nhất là xây dựng **Pipeline Single Source of Truth (SSoT)**: chỉ định nghĩa dữ liệu mạng **một lần duy nhất bằng YAML**, dùng Python tự động kiểm định toán học và sinh ra toàn bộ cấu hình, bảng biểu, sơ đồ.

```mermaid
flowchart TD
    SSOT["Single Source of Truth (YAML)<br/>sites, vlans, subnets, devices, links, policies"]
    VAL["Bộ Kiểm Định Tự Động (Validators)<br/>Check 0% IP overlap, VLSM capacity, P2P symmetry, HSRP"]
    
    SSOT --> VAL
    VAL --> CFG["Jinja2 Config Generator<br/>configurations/{hq-hcmc,branch-hanoi,branch-danang,isp}/*.cfg"]
    VAL --> IPDOC["Workbook & Markdown Generator<br/>ipv4-subnetting.xlsx, ipv6-addressing.xlsx, vlan-allocation.md"]
    VAL --> DRAW["Draw.io XML Generator<br/>logical-topology.drawio, physical-topology.drawio"]
    VAL --> INV["Automation Inventory Sync<br/>automation/inventory/inventory.yaml"]
    
    INV --> AUTO["Python Netmiko Automation<br/>auto_provision.py + backup_configs.py + pytest Mock SSH"]
    CFG --> LAB["Môi trường Lab (EVE-NG / GNS3)<br/>Nạp cấu hình, chạy Test Matrix T01-T22 & Failover"]
```

### 4 lợi ích trực tiếp của kiến trúc này:
1. **Đổi 1 dòng YAML, cập nhật toàn hệ thống trong 2 giây:** Nếu giảng viên hoặc nhóm muốn đổi subnet/VLAN/interface theo image thực tế, chỉ cần sửa YAML và chạy lệnh build — toàn bộ `.cfg`, `.xlsx`, `.drawio` và `inventory.yaml` đồng bộ 100%.
2. **Chứng minh không lỗi logic trước khi bật máy ảo:** Script kiểm định tự động dùng thư viện chuẩn `ipaddress` để chứng minh toán học không có bất kỳ dải IPv4/IPv6 nào chồng lấn, đủ sức chứa >4.000 users & >10.000 IoT endpoints.
3. **File `.xlsx` và `.drawio` hợp lệ ngay từ code:** Dùng `openpyxl` sinh bảng Excel có định dạng chuẩn (formula/formatting rõ ràng) và sinh cấu trúc XML chuẩn cho Draw.io thay vì để file `0 byte` lỗi định dạng.
4. **Kiểm thử Automation ngay trên máy cá nhân (Offline Mock Testing):** Dùng `pytest` + `unittest.mock` giả lập kết nối SSH/Netmiko để test trọn vẹn logic *pre/post check, backup timestamp, secret redaction, fault isolation và idempotency* trước khi chạy thật trên EVE-NG/GNS3.

---

## 3. Ánh xạ Cấu trúc Thư mục & Sản phẩm Source Code

Bảng dưới đây ánh xạ từng yêu cầu trong Brief vào đúng cây thư mục hiện tại của repo:

| Thư mục / File hiện tại | Thành viên | Nội dung & Source Code sẽ xây dựng |
|---|---|---|
| `automation/ssot/` *(mới)* | Chung | Nguồn dữ liệu chuẩn YAML (`topology.yaml`, `addressing.yaml`, `policies.yaml`) + Jinja2 templates (`templates/ios/`) + script `build_all.py`. |
| `docs/01-requirement-analysis/requirements.md` | TV1 | Phân tích yêu cầu, ma trận truy vết Yêu cầu – Thiết kế – Test ID (`T01–T22`), và bảng 7 điểm mâu thuẫn cần xác nhận từ đề bài (Mục 9 Brief). |
| `docs/02-network-design/architecture.md` & `design-decisions.md` | TV1 | Phân tách rõ **Target Architecture** (đầy đủ EVPN-VXLAN, Dual-ISP, WLC/CAPWAP, ZTNA) và **Simulation Scope** (phạm vi chạy thật theo image), quyết định ASN, IGP/EGP, FHRP, QoS. |
| `docs/02-network-design/*.drawio` | TV1 | Sơ đồ `logical-topology.drawio` và `physical-topology.drawio` (XML hợp lệ, đầy đủ 3 site, 2 ISP, Data Center, Zone, Interface, Subnet, Demarcation). |
| `docs/03-ip-addressing/*` | TV1 | `ipv4-subnetting.xlsx`, `ipv6-addressing.xlsx` (sinh tự động bằng Python `openpyxl`), `vlan-allocation.md` (gồm bảng VLAN 10..99, 999, bảng Link P2P IPv4/IPv6 và DHCP Scopes). |
| `lab/topology/device-inventory.md` | TV1 + TV2 | Danh mục thiết bị chuẩn hóa hostname (`HCMC-CORE-SW01`, `HCMC-EDGE-RTR01`...), vai trò, image/NOS, RAM/vCPU, bảng nối dây từng cổng. |
| `configurations/{hq-hcmc,branch-hanoi,branch-danang,isp}/` | TV2 | Toàn bộ file cấu hình hoàn chỉnh `<HOSTNAME>.cfg` sinh từ Jinja2, phân tách rõ theo vai trò (`core/`, `distribution/`, `access/`, `edge/`, `routers/`, `switches/`). |
| `configurations/shared/{vlan,routing,security,services}/` | TV2 | Các module cấu hình chuẩn hóa dùng chung (VLAN baseline, OSPF/BGP policy lists, Zone/ACL templates, QoS class-map/policy-map, AAA/SSH/NTP/DHCP). |
| `automation/scripts/auto_provision.py` & `backup_configs.py` | TV3 | Script Python Netmiko chuẩn production: đọc `inventory.yaml`, nhận biến môi trường/`getpass`, pre/post-check (`show running-config`, `show ip int brief`), idempotent diffing, `--dry-run`, logging che secret. |
| `automation/requirements.txt` & `.env.example` | TV3 | Khai báo thư viện (`netmiko`, `pyyaml`, `python-dotenv`, `jinja2`, `openpyxl`, `pytest`) và mẫu cấu hình biến môi trường an toàn. |
| `testing/{connectivity,routing,redundancy,security,qos,automation}/` | TV3 | Kế hoạch kiểm thử chi tiết (`T01–T22`), bảng ghi kết quả thực tế (mặc định `Pending Lab Execution` — tuyệt đối không bịa output), bộ script `validate_ssot.py` và unit test `test_automation.py`. |
| `docs/report/report-source.md` & `demo-checklist.md` | Cả nhóm | Bản thảo Markdown đầy đủ của Technical Explanation Report (sẵn sàng xuất PDF sau khi có evidence thật) và kịch bản Live Demo 15 phút theo phút. |

---

## 4. Thiết kế Kỹ thuật cho các Hạng mục Phức tạp

### 4.1. Bộ công cụ Kiểm định tĩnh (`testing/automation/validate_network.py`)
Chạy tự động sau mỗi lần chỉnh sửa thiết kế để cam kết **0 lỗi cấu hình cơ bản**:
- Kiểm tra mọi subnet IPv4 VLSM và IPv6 `/64`, `/127` không bị overlap trên toàn mạng TVI.
- Kiểm tra dung lượng khả dụng từng subnet đáp ứng quy mô (HQ >2.000 users, HN >1.500 users, ĐN >500 users + >10.000 IoT, mở rộng 10.000+ users năm 2030).
- Kiểm tra tính nhất quán gateway: Virtual IP `.1` (HSRP/VRRP), Peer A `.2`, Peer B `.3` nằm đúng trong từng SVI subnet; các branch SVI có trỏ `ip helper-address 10.10.32.10`.
- Quét bảo mật tĩnh (Secret & Policy Lint): Đảm bảo không có password dạng cleartext chưa mã hóa/biến hóa và không dùng VLAN 1 cho dữ liệu người dùng.

### 4.2. Kiến trúc Python Network Automation (`automation/scripts/`)
Thiết kế vượt chuẩn yêu cầu Step 9 của đề bài:
- **Quản lý xác thực an toàn:** Đọc `TVI_NET_USERNAME`, `TVI_NET_PASSWORD`, `TVI_NET_SECRET` từ `.env` hoặc hỏi qua `getpass.getpass()`. Tích hợp `SecretRedactingFilter` gắn vào Python `logging` để đảm bảo mật khẩu không bao giờ xuất hiện trong `automation/logs/automation.log` ngay cả khi văng trace lỗi.
- **Quy trình 5 bước trên mỗi thiết bị:**
  1. Kết nối SSH với timeout rõ ràng; bắt riêng `NetmikoTimeoutException`, `NetmikoAuthenticationException`, `SSHException` để 1 node chết không làm gãy tiến trình của cả hệ thống.
  2. **Pre-check & Backup:** Thu thập `show running-config` và `show ip interface brief`, lưu vào `automation/backups/<hostname>_pre_<YYYYMMDD_HHMMSS>.cfg` và `.interfaces.txt`.
  3. **Idempotency Check:** Phân tích cấu hình hiện tại (kiểm tra danh sách VLAN, NTP server, logging host, AAA, banner). Chỉ sinh danh sách câu lệnh delta cho những phần chưa khớp. Nếu đã khớp 100%, ghi log `SKIPPED (Already Compliant)` và không ghi thay đổi thừa.
  4. **Push & Save:** Đẩy cấu hình delta (trừ khi bật cờ `--dry-run`) và lưu cấu hình (`write memory`).
  5. **Post-check & Diff:** Thu thập lại `show running-config` và `show ip interface brief` vào bản `_post_`, xuất tóm tắt unified diff để dễ chấm điểm và đưa vào `evidence/`.

> [!TIP]
> **Tổ chức môi trường Python sạch sẽ:** Sử dụng môi trường ảo `.venv` ngay trong dự án (`python -m venv .venv`) để cài đặt thư viện độc lập và chạy toàn bộ bộ generator + `pytest` mà không ảnh hưởng Python toàn cục trên máy.

---

## 5. Lộ trình Thực hiện Từng Giai đoạn (Incremental Phases)

| Giai đoạn | Mục tiêu chính | Đầu ra kiểm chứng được ngay |
|---|---|---|
| **Phase 1: SSoT, Quy hoạch IP & Kiến trúc** | Xây dựng dữ liệu nguồn YAML, script kiểm tra overlap IPv4/IPv6, sinh file `.xlsx`, `vlan-allocation.md`, `requirements.md`, `architecture.md`, `design-decisions.md`, `device-inventory.md` và 2 sơ đồ `.drawio`. | Script `pytest` báo `0 subnet overlaps`; file `.xlsx` và `.drawio` mở lên hiển thị đầy đủ bảng biểu và sơ đồ 3 site. |
| **Phase 2: Cấu hình Campus LAN & IP Services** | Viết Jinja2 templates và sinh cấu hình Baseline, VLAN (10..99, 999), 802.1Q Trunk, LACP EtherChannel, RSTP/MSTP Root Primary/Secondary, HSRP/VRRP, DHCP HQ & Relay, IPv6 Dual-Stack. | Đầy đủ file `.cfg` lớp Access/Core/Distribution tại HCMC, Hà Nội, Đà Nẵng và dịch vụ DHCP/DNS. |
| **Phase 3: Cấu hình Underlay, WAN, IPsec & BGP** | Bổ sung vào generator cấu hình OSPFv2/OSPFv3 nội bộ site, eBGP Dual-ISP (`65101`/`65102`), Tunnel IPsec Site-to-Site + BGP Inter-site (`65010`/`65020`/`65030`), NAT/PAT Local Breakout, và cấu hình DC Spine-Leaf. | File `.cfg` hoàn chỉnh cho toàn bộ Edge Routers, ISP Routers và Data Center Switches; kiểm định khớp 100% IP đầu-cuối. |
| **Phase 4: Security, QoS & Bộ Automation** | Tích hợp Zone/ACL cô lập Guest & IoT, L2 Security (DHCP Snooping, DAI, Port Security, SSHv2), QoS (Voice EF, Video AF31) vào `.cfg`. Hoàn thiện `auto_provision.py`, `backup_configs.py`, `inventory.yaml` và bộ `pytest` giả lập SSH. | Toàn bộ unit test của `automation/` chạy `PASSED`; chạy thử `--dry-run` xuất log và báo cáo chuẩn xác. |
| **Phase 5: Bộ Kiểm thử, Khung Báo cáo & Kịch bản Demo** | Sinh đầy đủ tài liệu test cases `T01–T22` trong `testing/`, hướng dẫn dựng lab từng bước trong `lab/`, khung báo cáo kỹ thuật và checklist Live Demo 15 phút. | Kiểm định chéo toàn bộ repo: Sơ đồ ↔ Bảng IP ↔ Cấu hình `.cfg` ↔ Inventory ↔ Test Plan đồng nhất tuyệt đối. |

> [!WARNING]
> **Ranh giới minh bạch (Lab vs Code Generation):** Tuân thủ nghiêm ngặt quy định của Brief: mọi kết quả kiểm thử trong `testing/` và báo cáo sẽ để trạng thái `Pending Lab Verification` cho đến khi chạy thực tế trên EVE-NG/GNS3 và cung cấp CLI output/screenshot vào `evidence/`. Tuyệt đối không tạo dữ liệu giả mạo output `show` hay tuyên bố SLA 99.99% thực nghiệm.

---

## 6. Các Quyết định Kỹ thuật Cần Nhóm Chốt Trước Khi Code Phase 1

1. **Nền tảng Lab & Image thiết bị dự kiến sử dụng:**
   - Dựng lab trên **EVE-NG** hay **GNS3** (hay Cisco CML)?
   - Dòng image cụ thể đang có là gì (ví dụ: **Cisco IOL / vIOS-L2 & vIOS-L3**, hay có thêm **CSR1000v / C8000v / Nexus 9000v / Arista vEOS**)? *(Quyết định cú pháp CLI chuẩn cho OSPFv3, IPsec VTI vs GRE-over-IPsec, HSRP v2 cho IPv6, và L2 security).*
2. **Hướng triển khai Data Center EVPN-VXLAN & Wireless WLC:**
   - Mô phỏng gọn phần fabric trong lab bằng **Routed L3 Leaf-Spine (Cisco vIOS/IOL)** kèm tài liệu + cấu hình tham chiếu EVPN-VXLAN/WLC ở phần *Target Architecture (Design-Only)* theo đúng Mục 5.3 của Brief để nhẹ RAM, hay máy nhóm đủ cấu hình để chạy Nexus 9000v/vEOS thật?
3. **Công cụ Automation chính (Step 9):**
   - Chọn **Python (`Netmiko` + `PyYAML`)** làm sản phẩm chính (kiểm soát pre/post check, backup timestamp, secret redaction và viết unit test rất mạnh), đồng thời viết thêm một playbook mẫu gọn trong `deploy_baseline.yml` (hoặc ghi chú rõ Python là hướng chính).
4. **Mô hình BGP & WAN Overlay:**
   - Giữ quy hoạch đề xuất trong Brief gồm **mỗi site một Private ASN riêng** (`HQ: 65010`, `Hanoi: 65020`, `Da Nang: 65030`, `ISP-A: 65101`, `ISP-B: 65102`) kết hợp **GRE over IPsec + eBGP Inter-site** (hỗ trợ cả IPv4 & IPv6 qua tunnel ổn định nhất trên mọi image Cisco IOS).
