# Báo cáo bài tập lớn - Secure Medical Record Transfer with MFA

## 1. Giới thiệu
Hệ thống này nhằm bảo vệ bệnh án khi truyền tải và truy cập bằng cách áp dụng xác thực kép, mã hóa dữ liệu và ghi log truy cập.

## 2. Mục tiêu bảo mật
- Tính bí mật: bệnh án được mã hóa.
- Tính toàn vẹn: ciphertext có thể phát hiện nếu bị sửa.
- Tính xác thực: người dùng cần đăng nhập và nhập MFA.
- Khả năng truy vết: hệ thống ghi log truy cập.

## 3. Kiến trúc hệ thống
- Frontend: giao diện web đơn giản.
- Backend: FastAPI.
- Authentication: bcrypt + MFA.
- Crypto: AES-GCM.
- Logging: audit log.

## 4. Kiểm thử
- Login đúng/sai
- MFA đúng/sai
- Ciphertext bị sửa
- Log được ghi

## 5. Kết luận
Hệ thống đã thể hiện được các nguyên lý bảo mật cần thiết cho đề tài và có thể mở rộng cho sản phẩm thực tế.
