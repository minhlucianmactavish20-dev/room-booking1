import json
from datetime import datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from accounts.decorators import approver_required
from accounts.models import Profile

from .forms import BookingForm, WaitlistForm
from .models import Booking, Room, Waitlist


def auto_cancel_no_show_bookings():
    """Tự động huỷ và nhả phòng cho các lượt đặt đã duyệt (APPROVED)
    nhưng không check-in sau 30 phút kể từ giờ bắt đầu."""
    now = timezone.now()
    threshold = now - timedelta(minutes=30)
    no_show_bookings = Booking.objects.filter(
        status=Booking.Status.APPROVED,
        start_time__lt=threshold,
        end_time__gt=now,
        checked_in_at__isnull=True,
    ).select_related("room")

    for b in no_show_bookings:
        b.status = Booking.Status.CANCELLED
        b.reject_reason = "Hệ thống tự động huỷ do không quét mã QR check-in sau 30 phút bắt đầu."
        b.save(update_fields=["status", "reject_reason"])
        notify_waitlist(b.room)


def notify_waitlist(room):
    for entry in Waitlist.objects.filter(room=room, notified=False):
        if not Booking.find_conflicts(room, entry.start_time, entry.end_time).exists():
            entry.notified = True
            entry.save(update_fields=["notified"])


@login_required
def dashboard(request):
    auto_cancel_no_show_bookings()
    my_bookings = (
        Booking.objects.filter(user=request.user)
        .select_related("room")
        .order_by("-start_time")
    )
    waitlist = list(
        Waitlist.objects.filter(user=request.user)
        .select_related("room")
        .order_by("start_time")
    )
    for entry in waitlist:
        # Kiểm tra trực tiếp: khung giờ này còn trống không?
        entry.available = not Booking.find_conflicts(
            entry.room, entry.start_time, entry.end_time
        ).exists()

    featured_rooms = Room.objects.filter(is_active=True)[:3]
    total_rooms_count = Room.objects.filter(is_active=True).count()
    approved_count = my_bookings.filter(status=Booking.Status.APPROVED).count()
    pending_count = my_bookings.filter(status=Booking.Status.PENDING).count()
    admin_stats = None
    profile = getattr(request.user, "profile", None)
    if request.user.is_superuser or request.user.is_staff or (profile and profile.is_admin):
        from django.db.models import Count
        now = timezone.now()
        today = timezone.localdate()
        day_start = timezone.make_aware(datetime.combine(today, time.min))
        day_end = day_start + timedelta(days=1)
        month_start = day_start.replace(day=1)
        active_now = Booking.objects.filter(
            status=Booking.Status.APPROVED, start_time__lte=now, end_time__gt=now
        ).count()
        top_rooms = list(
            Booking.objects.filter(status=Booking.Status.APPROVED, start_time__gte=month_start)
            .values("room__name").annotate(total=Count("id")).order_by("-total")[:5]
        )
        admin_stats = {
            "users_total": User.objects.count(),
            "students": Profile.objects.filter(role=Profile.Role.STUDENT).count(),
            "teachers": Profile.objects.filter(role=Profile.Role.TEACHER).count(),
            "pending_all": Booking.objects.filter(status=Booking.Status.PENDING).count(),
            "today": Booking.objects.filter(
                status__in=Booking.ACTIVE_STATUSES, start_time__gte=day_start, start_time__lt=day_end
            ).count(),
            "active_now": active_now,
            "month_approved": Booking.objects.filter(
                status=Booking.Status.APPROVED, start_time__gte=month_start
            ).count(),
            "rooms_active": Room.objects.filter(is_active=True).count(),
            "rooms_maint": Room.objects.filter(is_active=False).count(),
            "waitlist": Waitlist.objects.filter(notified=False).count(),
            "top_rooms": top_rooms,
            "recent_pending": list(
                Booking.objects.filter(status=Booking.Status.PENDING)
                .select_related("room", "user").order_by("start_time")[:5]
            ),
        }

    return render(request, "bookings/dashboard.html", {
        "admin_stats": admin_stats,
        "bookings": my_bookings,
        "waitlist": waitlist,
        "featured_rooms": featured_rooms,
        "total_rooms_count": total_rooms_count,
        "approved_count": approved_count,
        "pending_count": pending_count,
    })

    return render(request, "bookings/dashboard.html", {
        "bookings": my_bookings,
        "waitlist": waitlist,
        "featured_rooms": featured_rooms,
        "total_rooms_count": total_rooms_count,
        "approved_count": approved_count,
        "pending_count": pending_count,
    })


@login_required
def room_list(request):
    rooms = Room.objects.filter(is_active=True)
    return render(request, "bookings/room_list.html", {"rooms": rooms})


@login_required
def booking_create(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                booking = form.save(commit=False)
                locked_room = Room.objects.select_for_update().get(pk=booking.room.pk)
                booking.user = request.user
                booking.room = locked_room

                if booking.attendees > locked_room.capacity:
                    form.add_error("attendees", f"Số người tham gia ({booking.attendees}) vượt quá sức chứa phòng {locked_room.name} ({locked_room.capacity} chỗ).")
                elif Booking.find_conflicts(locked_room, booking.start_time, booking.end_time).exists():
                    form.add_error(None, "Phòng đã có người đặt trong khung giờ này.")
                else:
                    booking.save()
                    messages.success(request, "Đã gửi yêu cầu đặt phòng, vui lòng chờ duyệt.")
                    return redirect("dashboard")
    else:
        initial = {}
        for key in ("room", "purpose", "start_time", "end_time"):
            value = request.GET.get(key)
            if value:
                initial[key] = value
        form = BookingForm(initial=initial)

    return render(request, "bookings/booking_form.html", {"form": form})


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status in Booking.ACTIVE_STATUSES:
        booking.status = Booking.Status.CANCELLED
        booking.save()
        notify_waitlist(booking.room)
        messages.success(request, "Đã hủy lượt đặt phòng.")
    return redirect("dashboard")



@login_required
@require_POST
def waitlist_join(request):
    form = WaitlistForm(request.POST)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, "Đã đăng ký vào hàng chờ. Khi phòng trống, bạn sẽ thấy thông báo ở trang chủ.")
        return redirect("dashboard")
    return render(request, "bookings/booking_form.html", {"form": form})


@login_required
@require_POST
def waitlist_leave(request, pk):
    entry = get_object_or_404(Waitlist, pk=pk, user=request.user)
    entry.delete()
    messages.success(request, "Đã rời khỏi hàng chờ.")
    return redirect("dashboard")



@approver_required
def approval_list(request):
    pending = (
        Booking.objects.filter(status=Booking.Status.PENDING)
        .select_related("room", "user")
        .order_by("start_time")
    )
    return render(request, "bookings/approval_list.html", {"bookings": pending})


@approver_required
@require_POST
def booking_approve(request, pk):
    with transaction.atomic():
        booking = get_object_or_404(Booking.objects.select_for_update(), pk=pk)

        if booking.status != Booking.Status.PENDING:
            messages.error(request, "Lượt đặt này đã được xử lý trước đó.")
            return redirect("approval_list")

        conflicts = Booking.find_conflicts(
            booking.room, booking.start_time, booking.end_time, exclude_pk=booking.pk
        ).filter(status=Booking.Status.APPROVED)
        if conflicts.exists():
            messages.error(request, "Không thể duyệt: phòng đã có lượt được duyệt trong khung giờ này.")
            return redirect("approval_list")

        booking.status = Booking.Status.APPROVED
        booking.approver = request.user
        booking.save()

    messages.success(request, "Đã duyệt lượt đặt phòng.")
    return redirect("approval_list")


@approver_required
@require_POST
def booking_reject(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    if booking.status != Booking.Status.PENDING:
        messages.error(request, "Lượt đặt này đã được xử lý trước đó.")
        return redirect("approval_list")

    reason = request.POST.get("reason", "").strip()
    if not reason:
        messages.error(request, "Vui lòng nhập lý do từ chối.")
        return redirect("approval_list")

    booking.status = Booking.Status.REJECTED
    booking.reject_reason = reason
    booking.approver = request.user
    booking.save()
    notify_waitlist(booking.room)

    messages.success(request, "Đã từ chối lượt đặt phòng.")
    return redirect("approval_list")


def nexus_view(request):
    """Render Nexus 3D Interactive UI."""
    return render(request, "nexus-rooms.html")

def api_nexus_data(request):
    """Cung cấp dữ liệu phòng và các lượt đặt phòng thực tế từ Database."""
    auto_cancel_no_show_bookings()
    rooms = Room.objects.filter(is_active=True).order_by("name")
    rooms_data = []

    coord_map = {
        'A101': (-8.4, -3.4, 'A'), 'A102': (-8.4, 3.4, 'A'),
        'B201': (-2.8, -3.4, 'B'), 'B202': (-2.8, 3.4, 'B'),
        'C301': (2.8, -3.4, 'C'),  'C302': (2.8, 3.4, 'C'),
        'C303': (8.4, -3.4, 'C'),  'C304': (8.4, 3.4, 'C')
    }

    price_map = {
        'A101': 150000, 'A102': 130000,
        'B201': 300000, 'B202': 250000,
        'C301': 500000, 'C302': 220000,
        'C303': 120000, 'C304': 350000
    }

    for idx, r in enumerate(rooms):
        code = r.name.split()[-1] if any(c in r.name for c in ['A1', 'B2', 'C3']) else f"P{r.id}"
        if code not in coord_map:
            coord_map[code] = ((idx % 4 - 1.5) * 5.6, 3.4 if idx >= 4 else -3.4, 'A')

        eq_list = []
        eq_lower = r.equipment.lower()
        if 'pc' in eq_lower or 'máy tính' in eq_lower: eq_list.append('pc')
        if 'chiếu' in eq_lower: eq_list.append('pj')
        if 'hòa' in eq_lower or 'hoà' in eq_lower: eq_list.append('ac')
        if not eq_list: eq_list = ['pj', 'ac']

        x, z, building = coord_map[code]
        rooms_data.append({
            'c': code,
            'n': r.name,
            'b': building,
            'cap': r.capacity,
            'eq': eq_list,
            'x': x,
            'z': z,
            'w': 5,
            'd': 5,
            'h': 0.7 + r.capacity / 120.0 * 1.6,
            's': 'free',
            'loc': r.location or f"Tòa {building}",
            'p': price_map.get(code, 200000),
            'id': r.id
        })

    bookings = Booking.objects.select_related('room', 'user').exclude(status=Booking.Status.CANCELLED)
    bookings_data = []
    for b in bookings:
        code = b.room.name.split()[-1] if any(c in b.room.name for c in ['A1', 'B2', 'C3']) else f"P{b.room.id}"
        day_idx = b.start_time.weekday()
        f_hour = b.start_time.hour
        t_hour = b.end_time.hour if b.end_time.hour > f_hour else f_hour + 2

        bookings_data.append({
            'id': b.id,
            'r': code,
            'd': day_idx,
            'date': b.start_time.strftime('%Y-%m-%d'),
            'f': f_hour,
            't': t_hour,
            'n': b.purpose or f"Đặt phòng ({b.user.first_name or b.user.username})",
            'u': b.user.username,
            'tot': (t_hour - f_hour) * price_map.get(code, 200000),
            'st': 'ok' if b.status == Booking.Status.APPROVED else ('awaiting' if b.status == Booking.Status.PENDING else b.status)
        })

    user_info = None
    users_list = []
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        role = profile.role if profile else ('admin' if request.user.is_staff or request.user.is_superuser else 'student')
        is_admin = profile.is_admin if profile else (request.user.is_staff or request.user.is_superuser)
        user_info = {
            'username': request.user.username,
            'name': request.user.first_name or request.user.username,
            'role': role,
            'is_admin': is_admin,
            'email': request.user.email
        }
        if is_admin:
            for u in User.objects.all().order_by('-date_joined'):
                p = getattr(u, 'profile', None)
                u_role = p.role if p else ('admin' if u.is_superuser or u.is_staff else 'student')
                u_bookings = u.bookings.all()
                approved_spent = sum((b.end_time.hour - b.start_time.hour) * price_map.get(b.room.name.split()[-1], 200000) for b in u_bookings if b.status == Booking.Status.APPROVED)
                users_list.append({
                    'id': u.id,
                    'username': u.username,
                    'name': u.first_name or u.username,
                    'email': u.email,
                    'role': u_role,
                    'is_superuser': u.is_superuser,
                    'is_staff': u.is_staff,
                    'date_joined': u.date_joined.strftime('%d/%m/%Y'),
                    'bookings_count': u_bookings.exclude(status=Booking.Status.CANCELLED).count(),
                    'total_spent': approved_spent
                })

    return JsonResponse({
        'rooms': rooms_data,
        'bookings': bookings_data,
        'user': user_info,
        'users': users_list
    })

@csrf_exempt
def api_nexus_login(request):
    """API xác thực đăng nhập trực tiếp từ modal Nexus vào Django session."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')
        if not username or not password:
            return JsonResponse({'success': False, 'message': 'Vui lòng nhập tài khoản và mật khẩu'}, status=400)

        user = authenticate(request, username=username, password=password)
        if not user and '@' in username:
            matched = User.objects.filter(email__iexact=username).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None:
            if not user.is_active:
                return JsonResponse({'success': False, 'message': 'Tài khoản đã bị khoá.'}, status=403)
            auth_login(request, user)
            profile = getattr(user, 'profile', None)
            role = profile.role if profile else ('admin' if user.is_staff or user.is_superuser else 'student')
            is_admin = profile.is_admin if profile else (user.is_staff or user.is_superuser)
            return JsonResponse({
                'success': True,
                'message': 'Đăng nhập thành công!',
                'user': {
                    'username': user.username,
                    'name': user.first_name or user.username,
                    'role': role,
                    'is_admin': is_admin,
                    'email': user.email
                }
            })
        else:
            return JsonResponse({'success': False, 'message': 'Sai tên tài khoản hoặc mật khẩu.'}, status=401)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_register(request):
    """API đăng ký tài khoản mới và đăng nhập tự động vào Django session."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')
        name = data.get('name', '').strip() or username
        email = data.get('email', '').strip() or f"{username}@example.com"
        role_choice = data.get('role', Profile.Role.STUDENT)
        if role_choice not in [Profile.Role.STUDENT, Profile.Role.TEACHER, Profile.Role.ADMIN]:
            role_choice = Profile.Role.STUDENT

        if not username or not password:
            return JsonResponse({'success': False, 'message': 'Vui lòng nhập tài khoản và mật khẩu'}, status=400)

        if User.objects.filter(username__iexact=username).exists():
            return JsonResponse({'success': False, 'message': 'Tài khoản này đã tồn tại!'}, status=400)

        user = User.objects.create_user(username=username, email=email, password=password, first_name=name)
        if hasattr(user, 'profile'):
            user.profile.role = role_choice
            user.profile.save()
        else:
            Profile.objects.create(user=user, role=role_choice)

        auth_login(request, user)
        profile = user.profile
        return JsonResponse({
            'success': True,
            'message': 'Đăng ký tài khoản thành công!',
            'user': {
                'username': user.username,
                'name': user.first_name or user.username,
                'role': profile.role,
                'is_admin': profile.is_admin,
                'email': user.email
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_logout(request):
    """API đăng xuất khỏi Django session."""
    auth_logout(request)
    return JsonResponse({'success': True, 'message': 'Đã đăng xuất thành công'})

@csrf_exempt
def api_nexus_book(request):
    """API lưu lượt đặt phòng trực tiếp từ giao diện Nexus vào Database với Transaction Lock & Rules Engine."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Vui lòng đăng nhập trước khi đặt phòng!'}, status=401)

    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)

    try:
        data = json.loads(request.body)
        room_code = data.get('room', '')
        day_idx = int(data.get('day', 0))
        f_hour = int(data.get('from', 8))
        t_hour = int(data.get('to', 10))
        purpose = data.get('purpose', '').strip() or 'Đặt phòng qua hệ thống Nexus 3D'
        attendees = int(data.get('attendees', 1) or 1)
        recurring_weeks = int(data.get('recurring_weeks', 1) or 1)
        is_recurring = bool(data.get('is_recurring', False) and recurring_weeks > 1)
        target_date_str = data.get('date', '').strip()

        # 1. Kiểm tra khung giờ mở cửa (07:00 - 22:00)
        if f_hour < 7 or t_hour > 22 or t_hour <= f_hour:
            return JsonResponse({'success': False, 'message': 'Giờ hoạt động của phòng từ 07:00 đến 22:00!'}, status=400)

        # 2. Giới hạn thời lượng mỗi lần đặt tối đa 4 tiếng
        duration_hours = t_hour - f_hour
        if duration_hours > 4:
            return JsonResponse({'success': False, 'message': 'Thời lượng mỗi lần đặt tối đa là 4 tiếng!'}, status=400)

        now = timezone.now()
        if target_date_str:
            try:
                target_date = datetime.strptime(target_date_str, '%Y-%m-%d').date()
            except Exception:
                target_date = now.date()
        else:
            current_day_idx = now.weekday()
            days_ahead = (day_idx - current_day_idx) % 7
            if days_ahead == 0 and f_hour <= now.hour:
                days_ahead = 7
            target_date = (now + timedelta(days=days_ahead)).date()

        start_dt = timezone.make_aware(datetime.combine(target_date, time(hour=f_hour, minute=0)))
        end_dt = timezone.make_aware(datetime.combine(target_date, time(hour=t_hour, minute=0)))

        # 3. Không cho đặt quá khứ và đặt trước quá 30 ngày
        if start_dt < now:
            return JsonResponse({'success': False, 'message': 'Không thể đặt phòng trong quá khứ!'}, status=400)
        if (target_date - now.date()).days > 30:
            return JsonResponse({'success': False, 'message': 'Chỉ được phép đặt phòng trước tối đa 30 ngày!'}, status=400)

        # 4. Phân quyền sinh viên vs giảng viên
        profile = getattr(request.user, 'profile', None)
        is_student = (profile and profile.is_student) and not (request.user.is_staff or request.user.is_superuser)

        if is_recurring and is_student:
            return JsonResponse({'success': False, 'message': 'Chức năng đặt lặp lại hàng tuần trong kỳ chỉ dành cho Giảng viên!'}, status=403)

        # Giới hạn số lượt đặt của sinh viên: tối đa 3 ca / tuần
        if is_student:
            week_start = timezone.make_aware(datetime.combine(target_date - timedelta(days=target_date.weekday()), time(0, 0)))
            week_end = week_start + timedelta(days=7)
            student_week_count = Booking.objects.filter(
                user=request.user,
                start_time__gte=week_start,
                start_time__lt=week_end,
                status__in=Booking.ACTIVE_STATUSES
            ).count()
            if student_week_count >= 3:
                return JsonResponse({'success': False, 'message': 'Sinh viên chỉ được đặt tối đa 3 ca trong một tuần để đảm bảo công bằng!'}, status=400)

        # 5. Khóa dòng phòng (Concurrency select_for_update) để chống double-booking
        with transaction.atomic():
            room = Room.objects.filter(name__icontains=room_code).first()
            if not room:
                room = Room.objects.first()
            locked_room = Room.objects.select_for_update().get(pk=room.pk)

            if not locked_room.is_active:
                return JsonResponse({'success': False, 'message': f'Phòng {locked_room.name} đang trong trạng thái bảo trì!'}, status=400)

            # Kiểm tra loại phòng đối với sinh viên
            if is_student and locked_room.room_type == Room.RoomType.MEETING:
                return JsonResponse({'success': False, 'message': 'Phòng họp (Meeting Room) chỉ dành riêng cho Giảng viên và Quản lý!'}, status=403)

            # Kiểm tra sức chứa
            if attendees > locked_room.capacity:
                return JsonResponse({
                    'success': False,
                    'message': f'Số người tham gia ({attendees}) vượt quá sức chứa phòng {locked_room.name} ({locked_room.capacity} người)!'
                }, status=400)

            # Xử lý đặt lặp lại (Recurring)
            if is_recurring and recurring_weeks > 1:
                all_slots = []
                for w in range(recurring_weeks):
                    s_w = start_dt + timedelta(weeks=w)
                    e_w = end_dt + timedelta(weeks=w)
                    if Booking.find_conflicts(locked_room, s_w, e_w).filter(status__in=Booking.ACTIVE_STATUSES).exists():
                        d_str = s_w.strftime('%d/%m/%Y')
                        return JsonResponse({
                            'success': False,
                            'message': f'Khung giờ tại tuần thứ {w+1} ({d_str}) đã bị trùng lịch! Không thể tạo lịch lặp lại.'
                        }, status=400)
                    all_slots.append((s_w, e_w))

                master_b = Booking.objects.create(
                    room=locked_room,
                    user=request.user,
                    purpose=f"{purpose} (Tuần 1/{recurring_weeks})",
                    attendees=attendees,
                    start_time=all_slots[0][0],
                    end_time=all_slots[0][1],
                    status=Booking.Status.PENDING,
                    is_recurring=True,
                    recurring_weeks=recurring_weeks
                )
                for idx, (s_w, e_w) in enumerate(all_slots[1:], start=2):
                    Booking.objects.create(
                        room=locked_room,
                        user=request.user,
                        purpose=f"{purpose} (Tuần {idx}/{recurring_weeks})",
                        attendees=attendees,
                        start_time=s_w,
                        end_time=e_w,
                        status=Booking.Status.PENDING,
                        is_recurring=True,
                        recurring_weeks=recurring_weeks,
                        parent_booking=master_b
                    )
                return JsonResponse({
                    'success': True,
                    'booking_id': master_b.id,
                    'message': f'Đã đặt lịch lặp lại thành công chuỗi {recurring_weeks} tuần! Vui lòng chuyển khoản để duyệt đơn.'
                })

            # Đặt 1 ca đơn lẻ
            conflicts = Booking.find_conflicts(locked_room, start_dt, end_dt).filter(status__in=Booking.ACTIVE_STATUSES)
            if conflicts.exists():
                return JsonResponse({'success': False, 'message': 'Khung giờ này đã có người đặt trước!'}, status=400)

            booking = Booking.objects.create(
                room=locked_room,
                user=request.user,
                purpose=purpose,
                attendees=attendees,
                start_time=start_dt,
                end_time=end_dt,
                status=Booking.Status.PENDING
            )

            return JsonResponse({
                'success': True,
                'booking_id': booking.id,
                'message': 'Đặt phòng thành công! Hãy chuyển khoản thanh toán để admin duyệt đơn.'
            })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_change_password(request):
    """API đổi mật khẩu trực tiếp từ giao diện Nexus."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        if not old_password or not new_password:
            return JsonResponse({'success': False, 'message': 'Vui lòng nhập mật khẩu cũ và mới'}, status=400)
        if not request.user.check_password(old_password):
            return JsonResponse({'success': False, 'message': 'Mật khẩu hiện tại không chính xác!'}, status=400)
        if len(new_password) < 6:
            return JsonResponse({'success': False, 'message': 'Mật khẩu mới phải có tối thiểu 6 ký tự!'}, status=400)
        request.user.set_password(new_password)
        request.user.save()
        from django.contrib.auth import update_session_auth_hash
        update_session_auth_hash(request, request.user)
        return JsonResponse({'success': True, 'message': 'Đổi mật khẩu thành công!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_approve(request):
    """API duyệt đơn đặt phòng từ giao diện Admin."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_approver)):
        return JsonResponse({'success': False, 'message': 'Bạn không có quyền duyệt đơn'}, status=403)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        with transaction.atomic():
            booking = get_object_or_404(Booking.objects.select_for_update(), pk=booking_id)
            if booking.status != Booking.Status.PENDING:
                return JsonResponse({'success': False, 'message': 'Đơn này đã được xử lý trước đó.'}, status=400)

            conflicts = Booking.find_conflicts(
                booking.room, booking.start_time, booking.end_time, exclude_pk=booking.pk
            ).filter(status=Booking.Status.APPROVED)
            if conflicts.exists():
                return JsonResponse({'success': False, 'message': 'Khung giờ này đã có đơn khác được duyệt!'}, status=400)

            booking.status = Booking.Status.APPROVED
            booking.approver = request.user
            booking.save()
            return JsonResponse({'success': True, 'message': f'Đã duyệt đơn #{booking.id}'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_reject(request):
    """API từ chối/hủy đơn đặt phòng với lý do."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_approver)):
        return JsonResponse({'success': False, 'message': 'Bạn không có quyền từ chối đơn'}, status=403)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        reason = data.get('reason', 'Quản trị viên từ chối').strip()
        booking = get_object_or_404(Booking, pk=booking_id)
        booking.status = Booking.Status.REJECTED
        booking.reject_reason = reason
        booking.approver = request.user
        booking.save()
        notify_waitlist(booking.room)
        return JsonResponse({'success': True, 'message': f'Đã từ chối đơn #{booking.id}'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_cancel(request):
    """API người dùng tự hủy đơn của mình."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        profile = getattr(request.user, 'profile', None)
        if request.user.is_superuser or (profile and profile.is_admin):
            booking = get_object_or_404(Booking, pk=booking_id)
        else:
            booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

        booking.status = Booking.Status.CANCELLED
        booking.save()
        notify_waitlist(booking.room)
        return JsonResponse({'success': True, 'message': f'Đã huỷ đơn #{booking.id}'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_admin_room_update(request):
    """Cập nhật thông tin phòng học trong Database."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_admin)):
        return JsonResponse({'success': False, 'message': 'Không có quyền quản trị'}, status=403)
    try:
        data = json.loads(request.body)
        room_code = data.get('room_code', '').strip()
        room_id = data.get('room_id')
        if room_id:
            room = get_object_or_404(Room, pk=room_id)
        elif room_code:
            room = Room.objects.filter(name__icontains=room_code).first()
            if not room:
                return JsonResponse({'success': False, 'message': f'Không tìm thấy phòng {room_code}'}, status=404)
        else:
            return JsonResponse({'success': False, 'message': 'Thiếu mã phòng'}, status=400)

        capacity = data.get('capacity')
        location = data.get('location')
        equipment = data.get('equipment')
        is_active = data.get('is_active')

        if capacity is not None:
            room.capacity = int(capacity)
        if location is not None:
            room.location = str(location).strip()
        if equipment is not None:
            if isinstance(equipment, list):
                # map list like ['pc', 'pj', 'ac'] to readable string
                eq_map = {'pc': 'PC cấu hình cao', 'pj': 'Máy chiếu', 'ac': 'Điều hoà'}
                room.equipment = ', '.join(eq_map.get(e, e) for e in equipment)
            else:
                room.equipment = str(equipment).strip()
        if is_active is not None:
            room.is_active = bool(is_active)
        room.save()
        return JsonResponse({'success': True, 'message': f'Đã cập nhật phòng {room.name} vào Database!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_admin_user_create(request):
    """Tạo tài khoản người dùng mới từ trang quản trị."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_admin)):
        return JsonResponse({'success': False, 'message': 'Không có quyền quản trị'}, status=403)
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')
        name = data.get('name', '').strip() or username
        email = data.get('email', '').strip() or f"{username}@example.com"
        role = data.get('role', Profile.Role.STUDENT)
        if not username or not password:
            return JsonResponse({'success': False, 'message': 'Vui lòng nhập tài khoản và mật khẩu'}, status=400)
        if User.objects.filter(username__iexact=username).exists():
            return JsonResponse({'success': False, 'message': 'Tài khoản này đã tồn tại!'}, status=400)

        is_admin_user = (role == Profile.Role.ADMIN)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=name,
            is_staff=is_admin_user
        )
        if hasattr(user, 'profile'):
            user.profile.role = role
            user.profile.save()
        else:
            Profile.objects.create(user=user, role=role)
        return JsonResponse({'success': True, 'message': f'Đã tạo tài khoản {username} thành công!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_admin_user_toggle_role(request):
    """Nâng/hạ quyền người dùng từ trang quản trị."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_admin)):
        return JsonResponse({'success': False, 'message': 'Không có quyền quản trị'}, status=403)
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        target_user = get_object_or_404(User, pk=user_id)
        if target_user.is_superuser:
            return JsonResponse({'success': False, 'message': 'Không thể thay đổi quyền của Superuser!'}, status=400)

        p = getattr(target_user, 'profile', None)
        if not p:
            p = Profile.objects.create(user=target_user, role=Profile.Role.STUDENT)

        new_role = data.get('role')
        if not new_role:
            # Cycle role: student -> teacher -> admin -> student
            if p.role == Profile.Role.STUDENT:
                new_role = Profile.Role.TEACHER
            elif p.role == Profile.Role.TEACHER:
                new_role = Profile.Role.ADMIN
            else:
                new_role = Profile.Role.STUDENT

        p.role = new_role
        p.save()
        target_user.is_staff = (new_role == Profile.Role.ADMIN)
        target_user.save()
        return JsonResponse({
            'success': True,
            'message': f'Đã chuyển vai trò của {target_user.username} thành {p.get_role_display()}!',
            'new_role': p.role
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@csrf_exempt
def api_nexus_admin_user_delete(request):
    """Xoá người dùng từ trang quản trị."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    profile = getattr(request.user, 'profile', None)
    if not (request.user.is_superuser or request.user.is_staff or (profile and profile.is_admin)):
        return JsonResponse({'success': False, 'message': 'Không có quyền quản trị'}, status=403)
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        target_user = get_object_or_404(User, pk=user_id)
        if target_user.is_superuser:
            return JsonResponse({'success': False, 'message': 'Không thể xoá Superuser!'}, status=400)
        if target_user == request.user:
            return JsonResponse({'success': False, 'message': 'Không thể tự xoá chính mình!'}, status=400)
        username = target_user.username
        target_user.delete()
        return JsonResponse({'success': True, 'message': f'Đã xoá tài khoản {username} thành công!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)
