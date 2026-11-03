# Assignment 2 — Large Enterprise Network Design and Implementation

Repository này dùng để thiết kế, mô phỏng, cấu hình và kiểm chứng mạng doanh nghiệp đa địa điểm cho TechViet Innovations (TVI). Hệ thống gồm trụ sở chính tại TP. Hồ Chí Minh (HCMC), campus R&D tại Hà Nội và trung tâm Logistics tại Đà Nẵng; kết nối WAN/ISP, trung tâm dữ liệu, người dùng nội bộ, IoT, khách và nhân sự làm việc từ xa.

> **Trạng thái:** Đây là cấu trúc khởi đầu. Các file tài liệu, bảng tính, sơ đồ, cấu hình và script hiện là placeholder; chưa có thiết kế đã xác nhận, cấu hình chạy được hay bằng chứng kiểm thử. File `.xlsx` và `.pdf` rỗng cần được thay bằng tài liệu hợp lệ trước khi nộp.

## Mục tiêu và phạm vi

Thiết kế cần đáp ứng các mục tiêu chính trong đề bài:

- Hỗ trợ ít nhất 4.000 người dùng nội bộ và 10.000 thiết bị IoT, có khả năng mở rộng.
- Đảm bảo tính sẵn sàng cao, loại bỏ điểm lỗi đơn ở các lớp mạng quan trọng và trình diễn failover.
- Phân tách Corporate, Engineering, Logistics/IoT, Guest và Management; kiểm soát luồng truy cập bằng ACL/chính sách phù hợp.
- Có kết nối WAN giữa ba địa điểm, truy cập Internet/cloud phù hợp và định tuyến được thiết kế rõ ràng.
- Dùng IPv4 VLSM và IPv6 phân cấp; VLAN và subnet phải nhất quán với sơ đồ, cấu hình và tài liệu.
- Xem xét các công nghệ theo khả năng mô phỏng: VLAN/802.1Q, STP, EtherChannel/LACP, HSRP/VRRP, OSPF, BGP, NAT/PAT, DHCP relay, QoS, bảo mật lớp 2 và tự động hóa bằng Python hoặc Ansible.
- Cung cấp báo cáo kỹ thuật, file cấu hình, topology mô phỏng, kiểm thử và demo trực tiếp.

## Cấu trúc repository

```text
Assignment-2/
├── README.md
├── .gitignore
├── docs/
│   ├── 01-requirement-analysis/  # Yêu cầu, giả định và tiêu chí chấp nhận
│   ├── 02-network-design/       # Kiến trúc, sơ đồ logic/vật lý, quyết định thiết kế
│   ├── 03-ip-addressing/        # IPv4 VLSM, IPv6 và phân bổ VLAN
│   └── report/                  # Báo cáo PDF cuối cùng
├── lab/
│   ├── eve-ng/project-files/    # Project EVE-NG (nếu chọn)
│   ├── gns3/project-files/     # Project GNS3 (nếu chọn)
│   └── topology/               # Danh mục thiết bị và thông tin lab
├── configurations/
│   ├── hq-hcmc/                 # Core, distribution, access, edge
│   ├── branch-hanoi/            # Router và switch tại Hà Nội
│   ├── branch-danang/           # Router và switch tại Đà Nẵng
│   ├── isp/                     # Cấu hình mô phỏng ISP
│   └── shared/                  # Cấu hình mẫu theo VLAN, routing, security, services
├── automation/
│   ├── inventory/               # Danh sách thiết bị automation
│   ├── scripts/                 # Python scripts
│   ├── playbooks/               # Ansible playbooks
│   ├── backups/                 # Bản sao cấu hình tạo ra khi chạy
│   ├── logs/                    # Nhật ký thực thi
│   └── requirements.txt         # Python dependencies nếu dùng
├── testing/
│   ├── connectivity/            # Ping, traceroute, reachability
│   ├── routing/                 # IGP/BGP và bảng định tuyến
│   ├── redundancy/              # Gateway/link failover
│   ├── security/                # ACL, phân đoạn, hardening
│   ├── qos/                     # Marking và ưu tiên lưu lượng
│   └── automation/              # Kiểm tra script/playbook
└── evidence/
    ├── topology/                # Ảnh topology/lab
    ├── configurations/          # Bằng chứng cấu hình
    ├── verification/            # Kết quả kiểm tra hoạt động
    └── failover/                # Bằng chứng chuyển đổi dự phòng
```

## Phân công công việc cho 3 người

Thay tên thành viên bên dưới bằng tên thật. Các phạm vi có điểm giao nhau; cả nhóm cần thống nhất địa chỉ IP, VLAN, tên thiết bị và giao thức trước khi cấu hình để tài liệu và lab không lệch nhau.

### Thành viên 1 — Phân tích yêu cầu, kiến trúc và địa chỉ IP

**Phụ trách chính:** `docs/01-requirement-analysis/`, `docs/02-network-design/`, `docs/03-ip-addressing/`, phối hợp `lab/topology/device-inventory.md`.

**Nhiệm vụ:**

1. Tách đề bài thành yêu cầu chức năng, yêu cầu hiệu năng, tính sẵn sàng, bảo mật, người dùng và tiêu chí kiểm chứng.
2. Ghi rõ giả định/phạm vi giới hạn của nền tảng lab; đánh dấu các yêu cầu không thể mô phỏng đầy đủ.
3. Thiết kế topology logic và vật lý cho HCMC, Hà Nội, Đà Nẵng, ISP/WAN và các vùng mạng.
4. Lập bảng IPv4 VLSM và kế hoạch IPv6 theo site/VLAN/link; kiểm tra không trùng subnet và có dự phòng mở rộng.
5. Đề xuất VLAN, gateway ảo, vùng bảo mật và quy ước hostname/interface; đồng bộ với người cấu hình.
6. Ghi lý do chọn kiến trúc và giao thức (ví dụ campus 2/3 tầng, OSPF/BGP, dự phòng, phân đoạn).
7. Cập nhật sơ đồ Draw.io và danh mục thiết bị dự kiến để thành viên 2 dựng lab.

**Bàn giao:** yêu cầu được phân tích, sơ đồ logic/vật lý, quyết định thiết kế, bảng IPv4/IPv6/VLAN và danh sách thiết bị thống nhất.

### Thành viên 2 — Dựng lab, cấu hình mạng và bảo mật

**Phụ trách chính:** `lab/eve-ng/` hoặc `lab/gns3/`, `configurations/`, phối hợp thiết kế với thành viên 1 và cung cấp trạng thái lab cho thành viên 3.

**Nhiệm vụ:**

1. Chọn EVE-NG, GNS3 hoặc nền tảng được nhóm phê duyệt; tạo topology mô phỏng theo sơ đồ đã thống nhất.
2. Đặt tên thiết bị và kết nối interface theo inventory; ghi rõ khác biệt giữa topology dự kiến và lab thực tế.
3. Triển khai VLAN, trunk, STP, EtherChannel/LACP và cấu hình lớp truy cập/phân phối/core theo khả năng image.
4. Triển khai gateway redundancy (HSRP/VRRP), DHCP tập trung/relay, định tuyến nội bộ OSPF và WAN/BGP/IPsec theo phạm vi đã chọn.
5. Cấu hình NAT/PAT, ACL/phân đoạn Guest–Corporate–IoT, bảo mật lớp 2 và các biện pháp hardening cần thiết.
6. Lưu cấu hình startup/running theo site và chức năng dưới `configurations/`; không commit mật khẩu thật hoặc khóa bí mật.
7. Phối hợp với thành viên 3 để xác định thiết bị có thể truy cập qua SSH/API và kịch bản automation khả thi.

**Bàn giao:** lab mở được, topology chạy ở mức cần thiết, cấu hình có tổ chức và danh sách giới hạn/mô phỏng đã biết.

### Thành viên 3 — Tự động hóa, kiểm thử, bằng chứng và báo cáo

**Phụ trách chính:** `automation/`, `testing/`, `evidence/`, `docs/report/technical-report.pdf`; phối hợp kiểm thử lab cùng thành viên 2.

**Nhiệm vụ:**

1. Chọn Python (ví dụ Netmiko/NAPALM) hoặc Ansible, dựa trên image và khả năng SSH/API của lab.
2. Tạo inventory thiết bị; dùng biến môi trường, prompt hoặc vault cho thông tin xác thực, không hardcode plaintext credentials.
3. Xây dựng quy trình tự động hóa phù hợp đề: baseline/VLAN provisioning hoặc backup cấu hình, có logging và xử lý lỗi cơ bản.
4. Lập test plan cho connectivity, routing, redundancy/failover, security, QoS và automation.
5. Chạy kiểm thử cùng thành viên 2; thu CLI output/ảnh chụp và lưu có tên dễ hiểu trong `evidence/`.
6. Ghi kết quả thực tế, lỗi, điều kiện thử nghiệm và giới hạn; không khẳng định tính năng chưa được kiểm chứng.
7. Tổng hợp báo cáo kỹ thuật PDF, chuẩn bị demo kết nối đầu-cuối, failover và chạy automation.

**Bàn giao:** automation có thể trình diễn, kế hoạch/kết quả kiểm thử, bằng chứng có thể truy vết và báo cáo kỹ thuật hoàn chỉnh.

### Phối hợp nhóm

- **Trước khi cấu hình:** cả ba chốt topology, hostname, VLAN, subnet, gateway, routing domain và phạm vi demo.
- **Trong khi triển khai:** thành viên 1 cập nhật thay đổi thiết kế; thành viên 2 cập nhật cấu hình/inventory; thành viên 3 cập nhật test plan và ghi nhận kết quả thực.
- **Trước khi nộp:** cả ba rà soát tính nhất quán giữa sơ đồ, bảng địa chỉ, cấu hình, kết quả kiểm thử và báo cáo.
- Mỗi người cần hiểu được phần mình trình bày và hỗ trợ giải thích giao diện giữa phần mình với hai phần còn lại.

## Quy ước lưu file

- Sơ đồ lưu dạng `.drawio` có thể chỉnh sửa; ảnh xuất dùng làm bằng chứng lưu trong `evidence/topology/`.
- Cấu hình đặt trong thư mục site/role tương ứng, đặt tên theo hostname, ví dụ `HCMC-CORE-SW01.cfg`.
- Bảng địa chỉ phải là nguồn chuẩn duy nhất; nếu thay subnet/VLAN, cập nhật sơ đồ, cấu hình, inventory và báo cáo liên quan.
- Lưu bản sao do automation tạo trong `automation/backups/`; không ghi đè bản cấu hình chuẩn mà không có kiểm soát phiên bản.
- Đặt tên ảnh/chứng cứ kèm nội dung và thời điểm, ví dụ `ospf-neighbor-hcmc-YYYYMMDD.png`.
- File project của EVE-NG/GNS3 có thể lớn; kiểm tra dung lượng và quyền phân phối image trước khi đưa lên repository.

## Bảo mật và thông tin nhạy cảm

- Không đưa mật khẩu, private key, token, cấu hình chứa secret hoặc image thiết bị có bản quyền lên Git.
- Dùng dữ liệu lab giả lập và thông tin xác thực riêng cho lab; thay credential mặc định trước demo.
- Chỉ lưu output cần thiết; che thông tin nhạy cảm trong ảnh chụp và báo cáo.
- `.gitignore` cần loại trừ credential cục bộ, log/backup runtime không cần chia sẻ và file tạm của công cụ.

## Tiến trình thực hiện gợi ý

1. **Thiết kế:** requirements, topology logic, IP/VLAN plan và duyệt nội bộ.
2. **Nền tảng:** dựng lab, kiểm tra node/link và quản lý cấu hình cơ bản.
3. **Campus/IP services:** VLAN, trunk, STP, LACP, gateway redundancy, DHCP.
4. **Routing/WAN:** OSPF, BGP hoặc tunnel đã chọn; xác minh route và reachability.
5. **Security/QoS/automation:** ACL/phân đoạn, hardening, QoS và script/playbook.
6. **Kiểm thử/nộp bài:** chạy test, chứng minh failover, hoàn tất báo cáo PDF và demo.

## Trạng thái file và cách bắt đầu

Các file tài liệu/cấu hình trong repository hiện được tạo để giữ đúng cấu trúc và chia việc. File `.xlsx` và `.pdf` rỗng chưa phải tài liệu hợp lệ; mở bằng công cụ phù hợp để tạo nội dung thật. Các file Draw.io cần được lưu thành diagram XML hợp lệ. Script Python, playbook YAML và inventory cũng cần được triển khai trước khi chạy.

Nhóm có thể bắt đầu bằng cách điền `requirements.md`, sau đó thống nhất `device-inventory.md`, sơ đồ topology và bảng địa chỉ. Chỉ sau khi các phần này thống nhất mới triển khai cấu hình và automation để giảm sai khác giữa thiết kế với lab.
