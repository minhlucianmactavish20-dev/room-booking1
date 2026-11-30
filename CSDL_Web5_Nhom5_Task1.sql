-- =============================================================================
-- ĐỒ ÁN MÔN HỌC: PHÁT TRIỂN ỨNG DỤNG WEB (WEB 5)
-- ĐỀ TÀI: HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & PHÒNG LAB CÓ KIỂM TRA XUNG ĐỘT
-- NHÓM: NHÓM 5 - BÁO CÁO CƠ SỞ DỮ LIỆU TASK 1 (ERD & CSDL QUAN HỆ)
-- CHUẨN HÓA: 3NF (THIRD NORMAL FORM)
-- =============================================================================

-- =============================================================================
-- PHẦN 1: ĐỊNH NGHĨA CẤU TRÚC BẢNG (DDL - DATA DEFINITION LANGUAGE)
-- =============================================================================

-- 1. Bảng VAITRO (Role Management - RBAC)
CREATE TABLE IF NOT EXISTS VAITRO (
    MAVT VARCHAR(20) PRIMARY KEY,
    TENVAITRO NVARCHAR(50) NOT NULL,
    MOTA NVARCHAR(255)
);

-- 2. Bảng NGUOIDUNG (User Authentication)
CREATE TABLE IF NOT EXISTS NGUOIDUNG (
    MAND INT AUTO_INCREMENT PRIMARY KEY,
    USERNAME VARCHAR(150) NOT NULL UNIQUE,
    PASSWORD VARCHAR(255) NOT NULL,
    HOTEN NVARCHAR(150) NOT NULL,
    EMAIL VARCHAR(254) NOT NULL UNIQUE,
    SDT VARCHAR(20),
    MAVT VARCHAR(20) NOT NULL,
    IS_ACTIVE BOOLEAN DEFAULT TRUE,
    DATE_JOINED DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_NGUOIDUNG_VAITRO FOREIGN KEY (MAVT) REFERENCES VAITRO(MAVT) ON DELETE RESTRICT
);

-- 3. Bảng PHONGHOC (Room Management)
CREATE TABLE IF NOT EXISTS PHONGHOC (
    MAPHONG INT AUTO_INCREMENT PRIMARY KEY,
    TENPHONG VARCHAR(100) NOT NULL UNIQUE,
    LOAIPHONG VARCHAR(20) NOT NULL, -- classroom (phòng học), lab (phòng máy), meeting (hội trường/phòng họp)
    TOANHA VARCHAR(150) NOT NULL,   -- Vị trí toà nhà, tầng
    SUCCHUA INT UNSIGNED NOT NULL CHECK (SUCCHUA > 0),
    TRANGTHAI VARCHAR(20) DEFAULT 'active', -- active, maintenance, inactive
    MOTA TEXT,
    IMAGE_URL VARCHAR(500)
);

-- 4. Bảng THIETBI (Equipment Inventory)
CREATE TABLE IF NOT EXISTS THIETBI (
    MATB INT AUTO_INCREMENT PRIMARY KEY,
    TENTB NVARCHAR(100) NOT NULL,
    LOAITB NVARCHAR(50) NOT NULL,
    HANGSX NVARCHAR(100)
);

-- 5. Bảng TRANG_BI (Quan hệ N-N giữa PHONGHOC và THIETBI)
CREATE TABLE IF NOT EXISTS TRANG_BI (
    MAPHONG INT NOT NULL,
    MATB INT NOT NULL,
    SOLUONG INT UNSIGNED NOT NULL DEFAULT 1 CHECK (SOLUONG > 0),
    PRIMARY KEY (MAPHONG, MATB),
    CONSTRAINT FK_TRANG_BI_PHONG FOREIGN KEY (MAPHONG) REFERENCES PHONGHOC(MAPHONG) ON DELETE CASCADE,
    CONSTRAINT FK_TRANG_BI_THIETBI FOREIGN KEY (MATB) REFERENCES THIETBI(MATB) ON DELETE CASCADE
);

-- 6. Bảng DATPHONG (Room Bookings & Transactions)
CREATE TABLE IF NOT EXISTS DATPHONG (
    MADAT INT AUTO_INCREMENT PRIMARY KEY,
    MAPHONG INT NOT NULL,
    MAND INT NOT NULL,
    MUCDICH NVARCHAR(200) NOT NULL,
    GIOBATDAU DATETIME NOT NULL,
    GIOKETTHUC DATETIME NOT NULL,
    STATUS VARCHAR(20) NOT NULL DEFAULT 'pending', -- pending, approved, rejected, cancelled
    REJECT_REASON TEXT,
    SONGUOI INT UNSIGNED NOT NULL DEFAULT 1,
    IS_RECURRING BOOLEAN DEFAULT FALSE,
    RECURRING_WEEKS INT UNSIGNED DEFAULT 1,
    MADAT_GOC INT NULL, -- Khóa ngoại đệ quy: Quan hệ CHUOI_LAP
    QR_TOKEN CHAR(32) NOT NULL UNIQUE,
    CHECKED_IN_AT DATETIME NULL,
    CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP,
    NGUOIDUYET_ID INT NULL,
    CONSTRAINT FK_DATPHONG_PHONG FOREIGN KEY (MAPHONG) REFERENCES PHONGHOC(MAPHONG) ON DELETE CASCADE,
    CONSTRAINT FK_DATPHONG_NGUOIDUNG FOREIGN KEY (MAND) REFERENCES NGUOIDUNG(MAND) ON DELETE CASCADE,
    CONSTRAINT FK_DATPHONG_NGUOIDUYET FOREIGN KEY (NGUOIDUYET_ID) REFERENCES NGUOIDUNG(MAND) ON DELETE SET NULL,
    CONSTRAINT FK_DATPHONG_CHUOI_LAP FOREIGN KEY (MADAT_GOC) REFERENCES DATPHONG(MADAT) ON DELETE CASCADE,
    CONSTRAINT CHK_THOIGIAN_DAT CHECK (GIOKETTHUC > GIOBATDAU)
);

-- 7. Bảng HANGCHO (Waitlist Management)
CREATE TABLE IF NOT EXISTS HANGCHO (
    MAHC INT AUTO_INCREMENT PRIMARY KEY,
    MAPHONG INT NOT NULL,
    MAND INT NOT NULL,
    MUCDICH NVARCHAR(200) NOT NULL,
    GIOBATDAU DATETIME NOT NULL,
    GIOKETTHUC DATETIME NOT NULL,
    SONGUOI INT UNSIGNED NOT NULL DEFAULT 1,
    CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP,
    STATUS VARCHAR(20) DEFAULT 'waiting', -- waiting, converted, expired
    CONSTRAINT FK_HANGCHO_PHONG FOREIGN KEY (MAPHONG) REFERENCES PHONGHOC(MAPHONG) ON DELETE CASCADE,
    CONSTRAINT FK_HANGCHO_NGUOIDUNG FOREIGN KEY (MAND) REFERENCES NGUOIDUNG(MAND) ON DELETE CASCADE
);

-- =============================================================================
-- PHẦN 2: NẠP DỮ LIỆU MẪU (DML - SEED DATA PIPELINE CHO TASK 1)
-- =============================================================================

-- 1. Khởi tạo Vai trò hệ thống
INSERT INTO VAITRO (MAVT, TENVAITRO, MOTA) VALUES
('admin', 'Quản trị viên', 'Toàn quyền quản trị hệ thống, quản lý phòng và tài khoản'),
('teacher', 'Giảng viên', 'Đặt phòng lab/lý thuyết, duyệt yêu cầu và đặt lặp lại theo tuần'),
('student', 'Sinh viên', 'Đặt phòng học thường tối đa 3 ca/tuần, yêu cầu duyệt');

-- 2. Khởi tạo Danh mục Thiết bị mẫu
INSERT INTO THIETBI (MATB, TENTB, LOAITB, HANGSX) VALUES
(1, 'Máy chiếu Laser 4K', 'Trình chiếu', 'Sony'),
(2, 'Dàn máy tính Core i7 (40 máy)', 'Thiết bị Lab', 'Dell OptiPlex'),
(3, 'Hệ thống Micro & Loa âm trần', 'Âm thanh', 'Bosch'),
(4, 'Điều hòa công nghiệp 48000 BTU', 'Làm mát', 'Daikin');

-- 3. Khởi tạo Danh mục Phòng học & Phòng Lab mẫu
INSERT INTO PHONGHOC (MAPHONG, TENPHONG, LOAIPHONG, TOANHA, SUCCHUA, TRANGTHAI, MOTA) VALUES
(1, 'Phòng 101 - A1', 'classroom', 'Tòa nhà A1 - Tầng 1', 60, 'active', 'Phòng học lý thuyết chuẩn chất lượng cao, máy chiếu, mic'),
(2, 'Phòng 201 - A1', 'classroom', 'Tòa nhà A1 - Tầng 2', 80, 'active', 'Giảng đường bậc thang, âm thanh vòm, 2 màn chiếu'),
(3, 'Lab 301 - CNTT', 'lab', 'Tòa nhà B2 - Tầng 3', 40, 'active', 'Phòng thực hành chuyên ngành mạng & hệ thống máy tính cấu hình cao'),
(4, 'Lab 302 - AI & Data', 'lab', 'Tòa nhà B2 - Tầng 3', 45, 'active', 'Phòng lab chuyên sâu Trí tuệ nhân tạo có card GPU chuyên dụng'),
(5, 'Hội trường C1', 'meeting', 'Tòa nhà C - Tầng 1', 150, 'active', 'Hội trường lớn tổ chức hội thảo, seminar, bảo vệ đồ án'),
(6, 'Phòng họp VIP - A2', 'meeting', 'Tòa nhà A2 - Tầng 2', 25, 'active', 'Phòng họp ban chủ nhiệm khoa, hội đồng thẩm định đồ án'),
(7, 'Phòng 102 - A1', 'classroom', 'Tòa nhà A1 - Tầng 1', 50, 'maintenance', 'Đang nâng cấp hệ thống điều hòa và bàn ghế học viên'),
(8, 'Lab 204 - IoT', 'lab', 'Tòa nhà B1 - Tầng 2', 35, 'active', 'Phòng thí nghiệm thực hành Vi điều khiển, Arduino và Raspberry Pi');

-- 4. Trang bị thiết bị vào phòng học (Bảng TRANG_BI)
INSERT INTO TRANG_BI (MAPHONG, MATB, SOLUONG) VALUES
(1, 1, 1), (1, 3, 1), (1, 4, 2),
(2, 1, 2), (2, 3, 1), (2, 4, 2),
(3, 1, 1), (3, 2, 1), (3, 4, 2),
(4, 1, 1), (4, 2, 1), (4, 4, 2),
(5, 1, 2), (5, 3, 2), (5, 4, 4);

-- 5. Tài khoản mẫu thử nghiệm (Mật khẩu chuẩn hash PBKDF2/SHA256 của Django)
-- Tài khoản 1: admin / admin123 (Quản trị viên)
-- Tài khoản 2: giaovien / giaovien123 (Giảng viên)
-- Tài khoản 3: sinhvien / sinhvien123 (Sinh viên)
INSERT INTO NGUOIDUNG (MAND, USERNAME, PASSWORD, HOTEN, EMAIL, SDT, MAVT, IS_ACTIVE) VALUES
(1, 'admin', 'pbkdf2_sha256', 'Quản trị viên Hệ thống', 'admin@example.com', '0901234567', 'admin', TRUE),
(2, 'giaovien', 'pbkdf2_sha256', 'ThS. Nguyễn Văn Giảng', 'giaovien@example.com', '0912345678', 'teacher', TRUE),
(3, 'sinhvien', 'pbkdf2_sha256', 'Trần Văn Sinh Viên', 'sinhvien@example.com', '0987654321', 'student', TRUE);

-- 6. Dữ liệu Đặt phòng mẫu phục vụ Demo trực tiếp
INSERT INTO DATPHONG (MADAT, MAPHONG, MAND, MUCDICH, GIOBATDAU, GIOKETTHUC, STATUS, SONGUOI, QR_TOKEN, NGUOIDUYET_ID) VALUES
(1, 3, 2, 'Dạy thực hành Lập trình Web Nhóm 5', '2026-12-01 07:30:00', '2026-12-01 11:30:00', 'approved', 40, 'a1b2c3d4e5f67890123456789abcdef0', 1),
(2, 1, 3, 'Họp nhóm thuyết trình môn CSDL', '2026-12-01 13:00:00', '2026-12-01 15:00:00', 'pending', 10, 'b2c3d4e5f6a7890123456789abcdef01', NULL);

-- =============================================================================
-- KẾT THÚC KỊCH BẢN TẠO CƠ SỞ DỮ LIỆU TASK 1
-- =============================================================================
