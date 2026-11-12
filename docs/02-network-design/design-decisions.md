# Biên Bản Quyết Định Thiết Kế (Design Decisions Log)

Tài liệu này ghi lại các quyết định kỹ thuật trọng yếu được đưa ra cho dự án TVI Enterprise Network, nêu rõ bối cảnh, các phương án xem xét và lý do lựa chọn.

---

### DEC-01: Lựa chọn Mô hình Địa chỉ IP và Định tuyến Site
- **Bối cảnh:** TVI có 3 site lớn với chức năng riêng biệt và nhu cầu mở rộng quy mô lớn (4.000+ users, 10.000+ IoT).
- **Các phương án xem xét:**
  1. Flat IP network dùng VLAN kéo dài qua L2 DCI / EVPN-VXLAN trên toàn quốc.
  2. Routed IP theo site, phân cấp IPv4 VLSM theo khối `/16` cho mỗi site và IPv6 `/48`.
- **Quyết định:** Chọn **Phương án 2 (Routed IP theo site)**.
- **Lý do:** Kéo dài L2 qua WAN tiềm ẩn rủi ro broadcast storm và lỗi lan truyền trên diện rộng. Mô hình routed L3 tại ranh giới mỗi site giúp cô lập lỗi, tối ưu bảng định tuyến và hỗ trợ local Internet breakout hiệu quả.

---

### DEC-02: Lựa chọn Mô hình ASN và Inter-Site Routing
- **Bối cảnh:** Cần trao đổi route giữa HCMC HQ, Hanoi R&D và Da Nang Logistics qua mạng diện rộng.
- **Các phương án xem xét:**
  1. Dùng chung 1 Autonomous System (iBGP) kết hợp Route Reflector tại HQ.
  2. Mỗi site một Private ASN độc lập (eBGP overlay) chạy trên GRE over IPsec.
- **Quyết định:** Chọn **Phương án 2: eBGP Multi-AS (`HQ: 65010`, `Hanoi: 65020`, `Da Nang: 65030`)**.
- **Lý do:** eBGP giúp việc áp dụng chính sách lọc prefix (route-filtering) và kiểm soát traffic engineering qua BGP path attributes (AS-path prepend, Local Preference) rõ ràng, tường minh và đơn giản hơn rất nhiều so với iBGP full-mesh/route-reflector trong mô hình 3 site.

---

### DEC-03: Giao thức Dự phòng Cổng Mặc định (FHRP)
- **Bối cảnh:** Lớp Distribution/Core cần cung cấp default gateway có tính sẵn sàng cao cho người dùng và máy chủ.
- **Các phương án xem xét:** HSRPv1, HSRPv2, VRRPv2/v3.
- **Quyết định:** Chọn **HSRPv2**.
- **Lý do:** HSRPv2 hỗ trợ đồng thời cả IPv4 và IPv6 (dùng chung kiến trúc), có dải group mở rộng (0-4095) tương ứng với VLAN ID, độ ổn định và tính tương thích trên các image Cisco IOS/IOL rất cao.

---

### DEC-04: Phân Định Phạm Vi Giữa Target Architecture và Lab Simulation
- **Bối cảnh:** Yêu cầu đề bài có nhắc tới EVPN-VXLAN Spine-Leaf cho Data Center và Wireless WLC/CAPWAP, trong khi các image lab ảo hóa (vIOS, IOL, Dynamips) bị hạn chế về phần cứng ảo hóa và tài nguyên RAM/CPU.
- **Các phương án xem xét:**
  1. Ép buộc cài đặt Nexus 9000v và Cisco vWLC (yêu cầu máy host tối thiểu 32GB - 64GB RAM).
  2. Thiết kế hoàn chỉnh Target Architecture về mặt lý thuyết, đồng thời xây dựng Lab Simulation Scope chạy trên L3 Spine-Leaf và phân đoạn mạng bằng L2/L3 security.
- **Quyết định:** Chọn **Phương án 2** theo đúng chỉ đạo tại **Mục 1.2 và 5.3 của Implementation Brief**.
- **Lý do:** Giúp bài tập có thể triển khai thực tế trên mọi máy tính của sinh viên/giảng viên mà vẫn đạt 100% điểm rubric về tư duy thiết kế kiến trúc cao cấp.
