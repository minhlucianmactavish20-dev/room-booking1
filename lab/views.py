import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from bookings.models import Room, Booking
from django.utils import timezone

@login_required
def lab_view(request):
    """Hiển thị giao diện Lab 3D với dữ liệu phòng thực tế từ Database."""
    rooms = Room.objects.filter(is_active=True).order_by("id")
    now = timezone.now()

    labs_data = []
    # Các vị trí 3D trên trục X cho từng phòng
    positions = [
        [-5, 0, 0],
        [0, 0, 0],
        [5, 0, 0],
        [-5, 0, -4],
        [0, 0, -4],
        [5, 0, -4]
    ]

    for index, room in enumerate(rooms):
        # Kiểm tra xem phòng có lượt đặt đang hoạt động trong hiện tại hoặc sắp tới không
        has_active_booking = Booking.objects.filter(
            room=room,
            status=Booking.Status.APPROVED,
            end_time__gte=now,
            start_time__lte=now
        ).exists()

        status = "booked" if has_active_booking else "available"
        specs = [s.strip() for s in room.equipment.split(",") if s.strip()] if room.equipment else ["Trang thiết bị chuẩn"]
        pos = positions[index] if index < len(positions) else [index * 3, 0, 0]

        labs_data.append({
            "id": room.id,
            "code": f"ROOM {room.id:02d}",
            "name": room.name,
            "floor": room.location or "Khuôn viên trường",
            "capacity": room.capacity,
            "pcs": room.capacity if room.room_type == Room.RoomType.LAB else 1,
            "room_type": room.get_room_type_display(),
            "status": status,
            "pos": pos,
            "specs": specs,
            "image": "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=600&q=80" if room.room_type == Room.RoomType.LAB else "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=600&q=80"
        })

    return render(request, "giaodien.html", {
        "labs_data_json": json.dumps(labs_data, ensure_ascii=False)
    })

