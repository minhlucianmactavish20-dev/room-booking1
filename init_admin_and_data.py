import os
import sys
import unicodedata
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
db_name = settings.DATABASES['default'].get('NAME')
if db_name and str(db_name).endswith('.sqlite3'):
    os.makedirs(os.path.dirname(str(db_name)), exist_ok=True)

from django.contrib.auth.models import User
from accounts.models import Profile
from bookings.models import Room


def remove_accents(text):
    text = text.replace('đ', 'd').replace('Đ', 'D')
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in nfkd if not unicodedata.combining(c))


def upsert_user(username, full_name, email, password, role, is_superuser=False):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={'email': email, 'first_name': full_name}
    )
    user.first_name = full_name
    user.email = email
    user.is_active = True
    user.is_staff = (role == Profile.Role.ADMIN or is_superuser)
    user.is_superuser = is_superuser
    user.set_password(password)
    user.save()

    if hasattr(user, 'profile'):
        user.profile.role = role
        user.profile.save()
    else:
        Profile.objects.create(user=user, role=role)
    return created


# 1. Tài khoản Quản trị viên (Admin)
upsert_user('admin', 'Quản trị viên', 'admin@university.edu.vn', 'admin123', Profile.Role.ADMIN, is_superuser=True)

# 2 & 3. Chỉ tạo 22 tài khoản mẫu GV/SV khi chạy kèm --with-users hoặc SEED_DEMO_USERS=1
if os.environ.get('SEED_DEMO_USERS') == '1' or '--with-users' in sys.argv:
    teachers = [
        ('giaovien', 'ThS. Nguyễn Văn A', 'giaovien123'),  # giữ tương thích tài khoản cũ
        ('gv_an', 'ThS. Nguyễn Văn An', None),
        ('gv_binh', 'TS. Trần Thị Bình', None),
        ('gv_cuong', 'ThS. Lê Minh Cường', None),
        ('gv_dung', 'TS. Phạm Thu Dung', None),
        ('gv_huy', 'ThS. Hoàng Quốc Huy', None),
        ('gv_khanh', 'TS. Vũ Ngọc Khánh', None),
        ('gv_lan', 'ThS. Đặng Phương Lan', None),
        ('gv_tuan', 'TS. Bùi Anh Tuấn', None),
    ]

    for uname, full_name, custom_pw in teachers:
        given_name = remove_accents(full_name.strip().split()[-1]).lower()
        pw = custom_pw or f"giaovien{given_name}"
        upsert_user(uname, full_name, f"{uname}@university.edu.vn", pw, Profile.Role.TEACHER)

    students = [
        ('sinhvien', 'Trần Thị B', 'sinhvien123'),  # giữ tương thích tài khoản cũ
        ('sv_anh', 'Nguyễn Minh Anh', None),
        ('sv_bao', 'Trần Đức Bảo', None),
        ('sv_chau', 'Lê Hoàng Châu', None),
        ('sv_dat', 'Phạm Gia Đạt', None),
        ('sv_ha', 'Võ Thị Hà', None),
        ('sv_khoa', 'Đặng Quang Khoa', None),
        ('sv_linh', 'Bùi Thảo Linh', None),
        ('sv_minh', 'Đỗ Tuấn Minh', None),
        ('sv_nam', 'Ngô Phương Nam', None),
        ('sv_ngan', 'Hồ Kim Ngân', None),
        ('sv_phuc', 'Vương Hoàng Phúc', None),
        ('sv_vy', 'Lý Thảo Vy', None),
    ]

    for uname, full_name, custom_pw in students:
        given_name = remove_accents(full_name.strip().split()[-1]).lower()
        pw = custom_pw or f"sinhvien{given_name}"
        upsert_user(uname, full_name, f"{uname}@university.edu.vn", pw, Profile.Role.STUDENT)

# 4. Danh sách nhiều Phòng học, Phòng Lab, Giảng đường & Phòng họp đa dạng
sample_rooms = [
    ('A101', 'Phòng học A101', 'Tòa A, tầng 1', 40, 'Máy chiếu, Điều hoà, Bảng từ', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&w=800&q=80'),
    ('A102', 'Phòng học A102', 'Tòa A, tầng 1', 30, 'Máy chiếu, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=800&q=80'),
    ('A103', 'Phòng học A103', 'Tòa A, tầng 1', 50, 'Máy chiếu, Điều hoà, Micro không dây', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=800&q=80'),
    ('A201', 'Phòng học thông minh A201', 'Tòa A, tầng 2', 60, 'Bảng tương tác thông minh, Máy chiếu 4K, Điều hoà, Âm thanh', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=800&q=80'),
    ('B201', 'Lab AI B201', 'Tòa B, tầng 2', 30, '30 PC GPU RTX cấu hình cao, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=800&q=80'),
    ('B202', 'Lab máy tính B202', 'Tòa B, tầng 2', 24, '24 PC cấu hình cao, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=800&q=80'),
    ('B203', 'Lab Mạng & An toàn thông tin B203', 'Tòa B, tầng 2', 32, '32 PC cấu hình cao, Router & Switch Cisco, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=800&q=80'),
    ('B204', 'Lab IoT & Nhúng B204', 'Tòa B, tầng 2', 28, '28 PC cấu hình cao, Bộ kit Arduino & ESP32, Oscilloscope, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=80'),
    ('B301', 'Lab Phần mềm & Cloud B301', 'Tòa B, tầng 3', 45, '45 PC cấu hình cao, Màn hình kép, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80'),
    ('C301', 'Giảng đường C301', 'Tòa C, tầng 3', 120, 'Máy chiếu laser, Hệ thống âm thanh, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=800&q=80'),
    ('C302', 'Phòng seminar C302', 'Tòa C, tầng 3', 60, 'Máy chiếu, Điều hoà, Micro hội thảo', Room.RoomType.MEETING, 'https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=800&q=80'),
    ('C303', 'Phòng studio C303', 'Tòa C, tầng 4', 20, 'Điều hoà, Đèn studio, Camera quay phim', Room.RoomType.MEETING, 'https://images.unsplash.com/photo-1517502884422-41eaead166d4?auto=format&fit=crop&w=800&q=80'),
    ('C304', 'Lab đồ hoạ C304', 'Tòa C, tầng 4', 36, '36 PC GPU đồ hoạ cao, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=800&q=80'),
    ('C305', 'Giảng đường lớn C305', 'Tòa C, tầng 3', 150, '2 Máy chiếu laser, Hệ thống âm thanh hội trường, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=800&q=80'),
    ('D401', 'Lab Robotics & Tự động hóa D401', 'Tòa D, tầng 4', 24, '24 PC cấu hình cao, Cánh tay Robot, Cảm biến công nghiệp, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=800&q=80'),
    ('D402', 'Lab Thực tế ảo VR/AR D402', 'Tòa D, tầng 4', 20, '20 PC GPU RTX, Kính VR, Máy chiếu 4K, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1592478411213-6153e4ebc07d?auto=format&fit=crop&w=800&q=80'),
    ('D403', 'Phòng họp Hội đồng D403', 'Tòa D, tầng 4', 25, 'Màn hình LED 4K, Hệ thống họp trực tuyến, Micro hội nghị, Điều hoà', Room.RoomType.MEETING, 'https://images.unsplash.com/photo-1431540015161-0bf868a2d407?auto=format&fit=crop&w=800&q=80'),
    ('E501', 'Lab Khoa học Dữ liệu E501', 'Tòa E, tầng 5', 40, '40 PC GPU RTX cấu hình cao, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80'),
]

for code, name, loc, cap, eq, rtype, img in sample_rooms:
    Room.objects.update_or_create(
        name=name,
        defaults={
            'location': loc,
            'capacity': cap,
            'equipment': eq,
            'room_type': rtype,
            'image_url': img,
            'is_active': True
        }
    )

print(f"Data init complete. Users: {User.objects.count()}, Rooms: {Room.objects.count()}")
