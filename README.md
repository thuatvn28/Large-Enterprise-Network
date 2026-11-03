# Assignment 2 — Client/Server Messaging and File Transfer

Repository này là bộ khung cho ứng dụng client/server hỗ trợ xác thực người dùng, nhắn tin và truyền file. Dự án được chia thành client, server và các thành phần dùng chung; giao tiếp dự kiến sử dụng TCP cho phiên kết nối đáng tin cậy và UDP nếu yêu cầu assignment cần chức năng tương ứng.

> **Trạng thái hiện tại:** mới có cấu trúc thư mục và file placeholder. Chưa có source code, giao thức hoàn chỉnh, chứng chỉ TLS hay test chạy được. `server/storage/accounts.json` bắt đầu bằng `{}`; `security/certificates/server.crt` và `server.key` đang rỗng, không dùng được để bật TLS.

## Mục tiêu dự án

- Xây dựng server có thể phục vụ nhiều client và quản lý vòng đời kết nối.
- Cho phép người dùng đăng ký/đăng nhập hoặc xác thực theo phạm vi yêu cầu của đề.
- Hỗ trợ gửi và nhận tin nhắn giữa người dùng qua server.
- Hỗ trợ gửi file, lưu file nhận được và thông báo trạng thái truyền.
- Định nghĩa định dạng packet/message dùng chung, có thể kiểm tra và mở rộng.
- Bảo vệ kết nối và dữ liệu nhạy cảm; không lưu mật khẩu dạng rõ và không commit private key thật.
- Kiểm thử giao thức, kết nối, nhắn tin và truyền file; ghi lại kiến trúc và luồng xử lý.

## Cấu trúc repository

```text
.
├── client/
│   ├── __init__.py
│   ├── main.py                 # Điểm khởi chạy client
│   ├── client.py               # Điều phối trạng thái và hành vi client
│   ├── connection.py           # Kết nối mạng tới server
│   ├── receiver.py             # Nhận và chuyển tiếp dữ liệu đến UI/service
│   ├── services/
│   │   ├── auth_service.py      # Yêu cầu xác thực phía client
│   │   ├── message_service.py   # Gửi/nhận tin nhắn
│   │   └── file_service.py      # Gửi/nhận file phía client
│   └── ui/
│       └── cli.py               # Giao diện dòng lệnh
├── server/
│   ├── __init__.py
│   ├── main.py                  # Điểm khởi chạy server
│   ├── server.py                # Khởi tạo listener và điều phối server
│   ├── client_handler.py        # Xử lý một client/phiên kết nối
│   ├── udp_server.py            # Thành phần UDP nếu được dùng
│   ├── managers/
│   │   ├── auth_manager.py      # Xác minh thông tin xác thực
│   │   ├── user_manager.py      # Quản lý tài khoản và trạng thái online
│   │   ├── message_router.py    # Định tuyến tin nhắn đến người nhận
│   │   └── file_manager.py      # Quản lý luồng và metadata file trên server
│   └── storage/
│       ├── accounts.json        # Kho tài khoản cho môi trường bài tập
│       └── transfers/           # File tạm/file đã nhận trên server
├── shared/
│   ├── protocol.py              # Quy tắc encode/decode và framing
│   ├── packet.py                # Cấu trúc packet/message
│   ├── message_types.py         # Loại message và thao tác
│   ├── constants.py             # Hằng số dùng chung
│   └── exceptions.py            # Exception của ứng dụng/giao thức
├── security/
│   ├── tls.py                   # Tích hợp TLS
│   └── certificates/            # Chứng chỉ cục bộ khi phát triển
├── tests/                       # Kiểm thử các thành phần và luồng chính
├── docs/
│   ├── architecture.md          # Kiến trúc và quyết định thiết kế
│   ├── protocol_specification.md # Đặc tả packet/message
│   └── sequence_diagrams/       # Sơ đồ trình tự các luồng
├── received_files/              # Thư mục nhận file phía client
├── requirements.txt             # Python dependencies
├── .gitignore
└── README.md
```

## Trách nhiệm các thành phần

### Client

Client cung cấp giao diện người dùng và chuyển thao tác thành request theo giao thức chung. `client.py` điều phối kết nối, xác thực, gửi tin nhắn và truyền file. `connection.py` chịu trách nhiệm kết nối/đóng kết nối và gửi nhận dữ liệu mức transport. `receiver.py` tiếp nhận dữ liệu đến để chuyển cho service phù hợp. UI không nên tự encode packet hoặc thao tác trực tiếp với socket.

### Server

Server nhận kết nối và tạo handler cho từng client. Handler đọc packet, kiểm tra loại request và gọi manager tương ứng. `user_manager.py` giữ trạng thái người dùng; `auth_manager.py` xác minh đăng nhập; `message_router.py` định tuyến tin nhắn; `file_manager.py` quản lý file và metadata. Không để một handler tự làm toàn bộ các trách nhiệm này.

### Giao thức dùng chung

Client và server phải dùng cùng một định nghĩa packet, loại message và quy tắc framing. Đặc tả cần nói rõ tối thiểu: trường header, phiên bản giao thức, loại message, độ dài payload, mã hóa chuỗi/metadata, cách xử lý packet không hợp lệ, timeout và phản hồi lỗi. TCP là luồng byte nên phải có cách xác định ranh giới message; không giả định một lần `recv` tương ứng đúng một packet.

### Lưu trữ và bảo mật

`accounts.json` chỉ phù hợp với quy mô bài tập; cần lưu mật khẩu bằng password hash có salt, không lưu plaintext. Thư mục `transfers/` và `received_files/` là dữ liệu runtime. Private key thật không được đưa lên repository. Chứng chỉ rỗng hiện tại chỉ giữ chỗ; khi phát triển TLS cục bộ, tạo chứng chỉ riêng theo hướng dẫn của nhóm và loại private key khỏi version control.

## Phân công công việc cho 3 người

Thay `Thành viên 1/2/3` bằng tên thật khi nhóm bắt đầu. Chia việc theo module để giảm xung đột file; mọi thay đổi về định dạng packet cần được thống nhất với cả nhóm trước khi triển khai.

### Thành viên 1 — Giao thức, packet và tài liệu kiến trúc

**Phụ trách chính:** `shared/`, `docs/architecture.md`, `docs/protocol_specification.md`, `docs/sequence_diagrams/`, cùng `tests/test_protocol.py` và `tests/test_packet.py`.

**Công việc:**

1. Rà soát yêu cầu assignment và lập danh sách chức năng, luồng sử dụng, giới hạn kỹ thuật.
2. Thiết kế format packet/message, quy tắc phân khung dữ liệu trên TCP và danh sách message type.
3. Xác định xử lý lỗi: packet thiếu/sai trường, payload quá lớn, phiên bản không hỗ trợ, client ngắt giữa chừng.
4. Viết đặc tả protocol có ví dụ cấu trúc request/response và quy tắc tương thích giữa client/server.
5. Vẽ sequence diagram cho đăng nhập, gửi tin nhắn và truyền file; mô tả vai trò client, server và storage.
6. Triển khai module dùng chung và test encode/decode, validate packet, dữ liệu lỗi.
7. Thông báo thay đổi giao thức cho thành viên 2 và 3; giữ tài liệu đồng bộ với implementation.

**Bàn giao:** API ổn định để client/server gọi; đặc tả giao thức; sơ đồ kiến trúc/sequence; test cho packet và protocol.

### Thành viên 2 — Server, quản lý người dùng và bảo mật

**Phụ trách chính:** `server/`, `security/`, `server/storage/`, cùng `tests/test_messaging.py`.

**Công việc:**

1. Xây dựng server startup, listener, đóng server có kiểm soát và quản lý nhiều client.
2. Viết client handler để nhận packet, gọi chức năng tương ứng và trả response theo giao thức của thành viên 1.
3. Triển khai đăng ký/đăng nhập hoặc cơ chế xác thực theo đề; hash mật khẩu và quản lý lỗi xác thực an toàn.
4. Quản lý user session/online status và định tuyến tin nhắn đến đúng người nhận.
5. Triển khai quản lý file phía server, giới hạn kích thước/đường dẫn, tên file an toàn và dọn file tạm phù hợp.
6. Tích hợp TLS nếu nằm trong yêu cầu; kiểm tra chứng chỉ/khóa được cấu hình mà không commit private key.
7. Viết test cho xử lý nhiều client, xác thực, định tuyến tin nhắn và lỗi/ngắt kết nối.

**Bàn giao:** server có thể khởi chạy; API/luồng kết nối được mô tả; lưu trữ runtime an toàn trong phạm vi bài tập; test server-side.

### Thành viên 3 — Client, giao diện, tích hợp và kiểm thử hệ thống

**Phụ trách chính:** `client/`, `received_files/`, `tests/test_connection.py`, `tests/test_file_transfer.py` và tích hợp cuối.

**Công việc:**

1. Xây dựng CLI cho thao tác kết nối, đăng nhập, xem trợ giúp, gửi tin nhắn, chọn file và thoát.
2. Viết lớp client và connection để kết nối server, gửi/nhận packet theo API chung và xử lý timeout/ngắt kết nối.
3. Tổ chức receiver để dữ liệu đến được chuyển đúng tới giao diện hoặc service.
4. Triển khai client service cho xác thực, nhắn tin và truyền file; không trộn logic giao diện với socket/protocol.
5. Viết test kết nối, gửi nhận tin nhắn và truyền file; kiểm tra file rỗng, file lớn, tên file bất thường và kết nối bị ngắt.
6. Tích hợp client với server và shared modules; kiểm tra luồng đầu-cuối trên môi trường sạch.
7. Cập nhật hướng dẫn chạy, cách cấu hình host/port, cách khởi tạo chứng chỉ phát triển và chuẩn bị demo.

**Bàn giao:** client CLI hoàn chỉnh theo yêu cầu; test client/integration; hướng dẫn chạy và kịch bản demo.

### Công việc chung và quy tắc phối hợp

- Cả ba thống nhất protocol, transport, giới hạn file và danh sách chức năng trước khi code song song.
- Thành viên 1 công bố interface của `shared/`; thành viên 2 và 3 dùng interface đó, không tự tạo format packet riêng.
- Thành viên 2 cung cấp cách chạy server và cấu hình endpoint; thành viên 3 tích hợp client dựa trên thông tin này.
- Mỗi thành viên viết test cho module mình phụ trách và cập nhật tài liệu khi hành vi thay đổi.
- Cả nhóm cùng chạy kiểm thử đầu-cuối, rà soát lỗi bảo mật cơ bản và chuẩn bị phần trình bày.
- Ghi nhận đóng góp thực tế của từng người; phân công trên README là kế hoạch ban đầu và có thể điều chỉnh theo tiến độ.

## Trình tự triển khai đề xuất

1. **Phân tích:** xác nhận chức năng bắt buộc, nền tảng chạy, giới hạn file và yêu cầu bảo mật từ đề.
2. **Chốt giao thức:** thống nhất message types, packet framing, mã lỗi và sequence diagram trước khi tích hợp.
3. **Dựng skeleton:** mỗi thành viên triển khai module của mình với interface thống nhất.
4. **Kiểm thử đơn vị:** test packet/protocol, auth/manager, kết nối và dịch vụ client riêng.
5. **Tích hợp:** chạy server và từ client thực hiện xác thực, gửi tin nhắn hai chiều, truyền file.
6. **Kiểm tra lỗi:** thử client ngắt kết nối, server không sẵn sàng, packet sai, file vượt giới hạn và người nhận offline.
7. **Hoàn thiện tài liệu/demo:** cập nhật kiến trúc, protocol, sequence diagrams, hướng dẫn và bằng chứng hoạt động.

## Cách clone và chuẩn bị môi trường

```bash
git clone <repository-url>
cd assignment-2
python -m venv .venv
```

Kích hoạt môi trường ảo:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

Sau khi nhóm chọn thư viện và thêm chúng vào `requirements.txt`, cài đặt bằng:

```bash
python -m pip install -r requirements.txt
```

Các lệnh chạy server/client sẽ được bổ sung sau khi entry point được triển khai. Hiện tại clone repository chỉ lấy về cấu trúc; chưa có chương trình để chạy.

## Kiểm thử

Các file trong `tests/` là vị trí dự kiến cho kiểm thử protocol, packet, connection, messaging và file transfer. Sau khi nhóm triển khai test, hướng dẫn chạy sẽ được thêm tại đây. Mục tiêu tối thiểu là kiểm thử riêng từng module và có một kịch bản end-to-end từ hai client qua server.

## Quy tắc dữ liệu và repository

- Không commit mật khẩu thật, token, private key hoặc dữ liệu tài khoản cá nhân.
- Không lưu mật khẩu dạng rõ; dùng password hashing phù hợp.
- Validate độ dài và nội dung packet trước khi xử lý payload.
- Không tin tên file hoặc đường dẫn do client gửi; chỉ ghi file vào thư mục đích do ứng dụng quản lý.
- Không dùng certificate/key placeholder rỗng; tạo chứng chỉ phát triển riêng khi cần TLS.
- Chỉ đưa dữ liệu demo giả vào `accounts.json`; xóa dữ liệu nhạy cảm trước khi nộp.

## Tiêu chí hoàn thành

- Server và ít nhất hai client có thể chạy đồng thời theo hướng dẫn.
- Người dùng có thể xác thực theo yêu cầu và gửi/nhận tin nhắn.
- File có thể được truyền, lưu đúng thư mục và nhận thông báo trạng thái/lỗi phù hợp.
- Packet lỗi và mất kết nối được xử lý mà không làm server dừng bất ngờ.
- Các test đã viết chạy được; tài liệu protocol và sequence diagram khớp với hành vi thực tế.
- Demo và phần trình bày giải thích được kiến trúc, luồng dữ liệu, cách xử lý lỗi và đóng góp từng thành viên.
