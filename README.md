# MedSecure

Hệ thống minh họa truyền tải hồ sơ bệnh án an toàn sử dụng xác thực đa yếu tố (MFA) và mã hóa có xác thực.

---

## Tính năng

- Xác thực người dùng.
- Xác thực đa yếu tố (MFA) bằng mã OTP tạm thời.
- Mã hóa mật khẩu bằng bcrypt.
- Mã hóa hồ sơ bệnh án bằng thuật toán AES-GCM.
- Ghi nhật ký (Audit Log) toàn bộ hoạt động.

### Chức năng hệ thống

- MFA kết hợp Session Token và Refresh Token.
- Mã hóa hồ sơ bệnh án bằng AES-GCM có xác thực.
- Phân quyền truy cập theo vai trò (Role-Based Access Control - RBAC).
- Quản lý hồ sơ bệnh án:
  - Tạo hồ sơ.
  - Xem danh sách hồ sơ.
  - Xem chi tiết hồ sơ.
  - Xóa hồ sơ.
- Nhật ký kiểm toán (Audit Log) có thể lọc theo:
  - Tên người dùng (Username).
  - Hành động (Action).
  - Mã yêu cầu (Request ID).
- Lưu trữ dữ liệu bằng SQLite cho:
  - Người dùng.
  - Phiên đăng nhập.
  - Hồ sơ bệnh án.
  - Nhật ký kiểm toán.

---

## Hướng dẫn chạy chương trình

Có hai cách để khởi động hệ thống:

### Cách 1

Nhấp đúp vào file:

```bat
start_server.bat
```

### Cách 2

Mở Command Prompt hoặc PowerShell và chạy:

```bat
cd /d d:\MedSecure
start_server.bat
```

Sau khi khởi động thành công, trình duyệt sẽ tự mở.

Hoặc truy cập thủ công tại:

```
http://127.0.0.1:8001/
```

---

## Tài khoản dùng thử

| Vai trò | Tên đăng nhập | Mật khẩu |
|----------|---------------|----------|
| Bác sĩ | doctor | doctor123 |
| Lưu trữ | archive | archive123 |
| Kiểm toán | auditor | auditor123 |

---

## Kiểm thử

Chạy các bài kiểm thử bằng lệnh:

```bash
d:/MedSecure/.venv/Scripts/python.exe -m pytest -q app/tests
```
