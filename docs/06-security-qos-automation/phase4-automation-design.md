# Phase 4 Network Automation Design & Framework Architecture
# Thiết Kế Khung Tự Động Hóa Mạng (Network Automation) Pha 4

**Project:** TVI Large Enterprise Network  
**Phase:** 4 — Infrastructure as Code & Network Automation  
**Technology Stack:** Python 3 + Netmiko + PyYAML + Mock Test Suite  
**Status:** Approved for Implementation

---

## 1. Mục Tiêu & Yêu Cầu Của Đồ Án (Assignment Step 9)

Chương trình tự động hóa mạng được thiết kế để giải quyết các bài toán vận hành thực tế cho toàn bộ 16 thiết bị trong hạ tầng TVI:
1. **Nạp Inventory từ bên ngoài:** File YAML độc lập, không hardcode địa chỉ IP hay danh sách thiết bị trong code.
2. **Quản lý thông tin xác thực an toàn:** Tuyệt đối không lưu mật khẩu trong code hay file Git; lấy thông tin qua biến môi trường (`TVI_NET_USER`, `TVI_NET_PASS`, `TVI_NET_SECRET`) hoặc nhập tương tác ẩn ký tự.
3. **Sao lưu trước và sau thay đổi (Pre & Post Change Backups):** Tự động thu thập `show running-config` và `show ip interface brief`, lưu trữ timestamped trong thư mục `automation/backups/`.
4. **Cấu hình Baseline tự động:** Cấu hình NTP, Syslog, Banner cảnh báo bảo mật, Timeout phiên đăng nhập và bảo vệ VTY.
5. **Khởi tạo VLAN động từ Payload:** Tạo hoặc cập nhật danh sách VLAN từ file YAML đầu vào một cách an toàn.
6. **Tính Bất Biến (Idempotency) & Chịu Lỗi (Fault Tolerance):**
   - Chạy lại nhiều lần không sinh ra lỗi hay cấu hình trùng lặp.
   - Khi một thiết bị gặp sự cố (mất kết nối hoặc sai mật khẩu), script sẽ ghi log lỗi và tiếp tục xử lý các thiết bị còn lại trong danh sách fleet.
7. **Kiểm thử Offline (Unit Tests):** Cung cấp bộ unit test độc lập sử dụng cơ chế giả lập (mocking), chạy kiểm tra logic mà không cần kết nối tới thiết bị mạng thật.

---

## 2. Cấu Trúc Thư Mục Chuẩn Hóa

```text
automation/
├── inventory/
│   └── inventory.yaml           # Danh bạ thiết bị (hostname, IP, role, site, device_type)
├── playbooks/
│   └── vlan_payload.yaml        # Dữ liệu VLAN chuẩn hóa cần áp dụng
├── scripts/
│   └── auto_provision.py       # Script tự động hóa chính (Netmiko engine)
├── tools/
│   ├── validate_ip_plan.py      # Validator Pha 1 (IP VLSM)
│   ├── validate_phase2_configs.py # Validator Pha 2 (L2/HSRP/DHCP)
│   ├── validate_phase3_configs.py # Validator Pha 3 (OSPF/BGP/IPsec)
│   └── validate_phase4_configs.py # Validator Pha 4 (Security/NAT/QoS/Automation)
├── tests/
│   └── test_auto_provision.py  # Unit test suite chạy offline
├── backups/                     # Thư mục lưu cấu hình sao lưu timestamped
└── logs/                        # Thư mục lưu nhật ký thực thi (không chứa mật khẩu)
```

---

## 3. Quy Trình Vận Hành (Execution Workflow)

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Network Engineer
    participant Script as auto_provision.py
    participant Env as Environment / Vault
    participant Device as Target Cisco Switch/Router
    participant Storage as Backups & Logs

    Admin->>Script: Run script (--dry-run or live)
    Script->>Env: Read TVI_NET_USER & TVI_NET_PASS
    Script->>Script: Load & Validate inventory.yaml
    loop For each device in fleet
        Script->>Device: Open SSH connection (Netmiko)
        Device-->>Script: Connection established
        Script->>Device: Execute 'show running-config' & 'show ip int brief'
        Script->>Storage: Save PRE-change backup (timestamped)
        alt Dry-Run Mode
            Script->>Admin: Display planned commands (No changes applied)
        else Live Mode
            Script->>Device: Push baseline config (NTP, Syslog, Banner)
            Script->>Device: Push dynamic VLANs from payload
            Script->>Device: Execute 'show running-config'
            Script->>Storage: Save POST-change backup
        end
        Script->>Device: Disconnect cleanly
        Script->>Storage: Log status (SUCCESS / SKIPPED)
    end
    Script->>Admin: Execution Summary (Total / Succeeded / Failed)
```

---

## 4. Quản Lý Thông Tin Xác Thực An Toàn (Credentials Model)

Cung cấp file mẫu [.env.example](file:///d:/Large-Enterprise-Network/.env.example) và đưa `.env` vào file [.gitignore](file:///d:/Large-Enterprise-Network/.gitignore).
Các biến môi trường chuẩn bao gồm:
- `TVI_NET_USER`: Tên đăng nhập SSH quản trị (ví dụ: `admin`).
- `TVI_NET_PASS`: Mật khẩu tài khoản quản trị.
- `TVI_NET_SECRET`: Mật khẩu Enable Privileged EXEC mode (`enable secret`).

Khi chạy, script sẽ tự động kiểm tra biến môi trường. Nếu không tìm thấy, script sẽ hiển thị thông báo nhập an toàn bằng thư viện `getpass` của Python, tuyệt đối không in ký tự ra màn hình console và không ghi mật khẩu vào file log.
