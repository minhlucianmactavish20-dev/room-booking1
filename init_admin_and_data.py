import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import Profile
from bookings.models import Room

# 1. Khởi tạo tài khoản Superuser Admin (admin / admin123)
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    admin.first_name = 'Quản trị viên'
    admin.save()
    if hasattr(admin, 'profile'):
        admin.profile.role = Profile.Role.ADMIN
        admin.profile.save()
    print("Created superuser admin/admin123")
else:
    admin = User.objects.get(username='admin')
    admin.set_password('admin123')
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    if hasattr(admin, 'profile'):
        admin.profile.role = Profile.Role.ADMIN
        admin.profile.save()
    print("Updated superuser admin/admin123")

# Khởi tạo tài khoản Giảng viên (giaovien / giaovien123)
if not User.objects.filter(username='giaovien').exists():
    gv = User.objects.create_user('giaovien', 'giaovien@university.edu.vn', 'giaovien123', first_name='ThS. Nguyễn Văn A')
    if hasattr(gv, 'profile'):
        gv.profile.role = Profile.Role.TEACHER
        gv.profile.save()
    else:
        Profile.objects.create(user=gv, role=Profile.Role.TEACHER)
    print("Created teacher giaovien/giaovien123")
else:
    gv = User.objects.get(username='giaovien')
    gv.set_password('giaovien123')
    gv.save()
    if hasattr(gv, 'profile'):
        gv.profile.role = Profile.Role.TEACHER
        gv.profile.save()
    print("Updated teacher giaovien/giaovien123")

# Khởi tạo tài khoản Sinh viên (sinhvien / sinhvien123)
if not User.objects.filter(username='sinhvien').exists():
    sv = User.objects.create_user('sinhvien', 'sinhvien@university.edu.vn', 'sinhvien123', first_name='Trần Thị B')
    if hasattr(sv, 'profile'):
        sv.profile.role = Profile.Role.STUDENT
        sv.profile.save()
    else:
        Profile.objects.create(user=sv, role=Profile.Role.STUDENT)
    print("Created student sinhvien/sinhvien123")
else:
    sv = User.objects.get(username='sinhvien')
    sv.set_password('sinhvien123')
    sv.save()
    if hasattr(sv, 'profile'):
        sv.profile.role = Profile.Role.STUDENT
        sv.profile.save()
    print("Updated student sinhvien/sinhvien123")

# 2. Khởi tạo dữ liệu danh sách phòng học mẫu lên Database
sample_rooms = [
    ('A101', 'Phòng học A101', 'Tòa A, tầng 1', 40, 'Máy chiếu, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&w=800&q=80'),
    ('A102', 'Phòng học A102', 'Tòa A, tầng 1', 30, 'Máy chiếu, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=800&q=80'),
    ('B201', 'Lab AI B201', 'Tòa B, tầng 2', 30, 'PC cấu hình cao, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=800&q=80'),
    ('B202', 'Lab máy tính B202', 'Tòa B, tầng 2', 24, 'PC cấu hình cao, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=800&q=80'),
    ('C301', 'Giảng đường C301', 'Tòa C, tầng 3', 120, 'Máy chiếu, Điều hoà', Room.RoomType.CLASSROOM, 'https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=800&q=80'),
    ('C302', 'Phòng seminar C302', 'Tòa C, tầng 3', 60, 'Máy chiếu, Điều hoà', Room.RoomType.MEETING, 'https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=800&q=80'),
    ('C303', 'Phòng studio C303', 'Tòa C, tầng 4', 20, 'Điều hoà', Room.RoomType.MEETING, 'https://images.unsplash.com/photo-1517502884422-41eaead166d4?auto=format&fit=crop&w=800&q=80'),
    ('C304', 'Lab đồ hoạ C304', 'Tòa C, tầng 4', 36, 'PC cấu hình cao, Máy chiếu, Điều hoà', Room.RoomType.LAB, 'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=800&q=80'),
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

print("Data init complete. Total rooms in DB:", Room.objects.count())
