# Kế hoạch triển khai đề tài: Secure Medical Record Transfer with MFA

## 1. Tóm tắt yêu cầu

Đề tài tập trung vào việc xây dựng hệ thống truyền và truy xuất bệnh án an toàn với các yêu cầu bảo mật bắt buộc:

- Người dùng đăng nhập bằng mật khẩu.
- Có bước xác thực thứ hai bằng OTP/token giả lập.
- Mật khẩu phải được lưu bằng bcrypt, Argon2id hoặc PBKDF2 kèm salt.
- Bệnh án phải được mã hóa bằng cơ chế có xác thực (AES-GCM).
- Có phân quyền tối thiểu: bác sĩ, nhân viên lưu trữ, auditor.
- Ghi log mọi lần truy cập bệnh án.
- Có kiểm thử cho đúng/sai và trường hợp bị sửa ciphertext.

## 2. Công nghệ đề xuất

- Ngôn ngữ: Python
- Framework: FastAPI hoặc Flask
- Mã hóa: cryptography
- Hash/password: bcrypt hoặc argon2-cffi
- Test: pytest
- Logging: logging module
- Cấu trúc dữ liệu: JSON/SQLite hoặc PostgreSQL nhẹ

## 3. Kiến trúc hệ thống đề xuất

```mermaid
flowchart LR
    U[User / Doctor / Staff / Auditor] --> UI[Frontend or CLI]
    UI --> Auth[Authentication Service]
    Auth --> DB[(User DB)]
    Auth --> MFA[MFA Service]
    UI --> Record[Medical Record Service]
    Record --> Crypto[Encryption Service]
    Crypto --> Store[(Encrypted Record Store)]
    Record --> Log[Audit Log Service]
    Log --> LogDB[(Log DB)]
    Record --> RBAC[Role-Based Access Control]
    RBAC --> Auth
```

## 4. Luồng xử lý chính

```mermaid
sequenceDiagram
    participant U as User
    participant S as Server
    participant DB as DB
    participant MFA as MFA
    participant CR as Crypto

    U->>S: Đăng nhập mật khẩu
    S->>DB: Kiểm tra mật khẩu đã hash
    DB-->>S: Kết quả
    S->>MFA: Yêu cầu OTP/token
    MFA-->>U: OTP giả lập
    U->>S: Truyền OTP/token
    S->>S: Xác thực MFA
    S->>CR: Giải mã bệnh án nếu đủ quyền
    CR-->>S: Dữ liệu bệnh án
    S->>DB: Ghi log truy cập
```

## 5. Lộ trình thực hiện

### Giai đoạn 1: Khung dự án
- Tạo cấu trúc thư mục.
- Cài đặt môi trường Python.
- Tạo file requirements.txt.
- Thiết lập FastAPI/Flask và cấu hình cơ bản.

### Giai đoạn 2: Xác thực và phân quyền
- Thiết kế model người dùng.
- Mã hóa mật khẩu bằng bcrypt/Argon2id.
- Xây dựng login/logout.
- Thêm role: doctor, archive_staff, auditor.
- Tạo decorator kiểm tra quyền truy cập.

### Giai đoạn 3: Xác thực kép
- Tạo MFA giả lập bằng OTP code ngẫu nhiên hoặc token tạm thời.
- Lưu token tạm thời trong bộ nhớ hoặc DB.
- Kiểm tra thời gian hiệu lực và số lần nhập.

### Giai đoạn 4: Bảo mật bệnh án
- Tạo module mã hóa AES-GCM.
- Tạo nonce riêng cho mỗi lần mã hóa.
- Tạo tag xác thực để phát hiện sửa đổi ciphertext.
- Tạo module giải mã và kiểm tra toàn vẹn.

### Giai đoạn 5: Replay và log
- Thêm nonce/session_id/timestamp cho mỗi yêu cầu truy cập.
- Ghi log truy cập an toàn, không lưu dữ liệu nhạy cảm thô.
- Chặn truy cập lặp lại hoặc truy cập không hợp lệ.

### Giai đoạn 6: Kiểm thử
- Test đăng nhập đúng/sai.
- Test MFA đúng/sai.
- Test sai quyền.
- Test sửa ciphertext.
- Test log truy cập.

### Giai đoạn 7: Báo cáo và demo
- Viết README.
- Tạo test report.
- Chuẩn bị video demo.
- Đẩy repository lên GitHub.

## 6. Cấu trúc thư mục đề xuất

```text
medsecure/
  app/
    auth/
    records/
    crypto/
    logs/
    models/
    schemas/
    tests/
  config/
  docs/
  requirements.txt
  README.md
```

## 7. Tiêu chí hoàn thành

Dự án được xem là hoàn thiện khi có:
- Chạy được ứng dụng.
- Có đăng nhập và MFA.
- Có mã hóa bệnh án có xác thực.
- Có phân quyền rõ ràng.
- Có log truy cập.
- Có test case đầy đủ.
- Có README và báo cáo.
