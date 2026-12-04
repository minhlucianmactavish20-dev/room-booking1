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

from .ai_assistant import draft_approval_feedback, generate_weekly_summary, recommend_rooms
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


def _is_admin_user(user):
    if not user or not user.is_authenticated:
        return False
    profile = getattr(user, "profile", None)
    return bool(user.is_superuser or user.is_staff or (profile and profile.is_admin))


def _room_code(room):
    tokens = room.name.strip().split()
    last = tokens[-1].upper() if tokens else ""
    if last and any(ch.isdigit() for ch in last) and len(last) <= 8:
        return last
    return f"P{room.id}"


def _resolve_room(room_id=None, room_code=""):
    if room_id:
        return Room.objects.filter(pk=room_id).first()
    code = (room_code or "").strip()
    if not code:
        return None
    if code.upper().startswith("P") and code[1:].isdigit():
        found = Room.objects.filter(pk=int(code[1:])).first()
        if found:
            return found
    return Room.objects.filter(name__icontains=code).first()


@login_required
def role_home(request):
    """Điều hướng sau đăng nhập theo vai trò:
    - Quản trị viên -> Giao diện mô phỏng 3D & Điều hành (Nexus)
    - Giáo viên / Sinh viên -> Cổng đăng ký & đặt phòng (SmartRoom Dashboard)
    """
    if _is_admin_user(request.user):
        return redirect("nexus_view")
    return redirect("dashboard")


@login_required
def dashboard(request):
    if _is_admin_user(request.user):
        return redirect("nexus_view")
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
    if _is_admin_user(request.user):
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


@login_required
def room_list(request):
    rooms = Room.objects.filter(is_active=True)
    return render(request, "bookings/room_list.html", {"rooms": rooms})


@login_required
def booking_create(request):
    if _is_admin_user(request.user):
        messages.info(request, "Tài khoản Quản trị viên dùng để điều phối toàn trường, không tự đặt phòng cá nhân.")
        return redirect("nexus_view")
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            profile = getattr(request.user, "profile", None)
            is_student = bool(profile and profile.is_student and not (request.user.is_staff or request.user.is_superuser))
            with transaction.atomic():
                booking = form.save(commit=False)
                locked_room = Room.objects.select_for_update().get(pk=booking.room.pk)
                booking.user = request.user
                booking.room = locked_room

                weeks = booking.recurring_weeks if booking.is_recurring else 1
                if is_student and booking.is_recurring:
                    form.add_error("is_recurring", "Chức năng đặt lặp lại hàng tuần chỉ dành cho Giảng viên.")
                elif is_student and locked_room.room_type != Room.RoomType.CLASSROOM:
                    form.add_error("room", f"Từ chối: Sinh viên chỉ có thể đặt Phòng học; {locked_room.get_room_type_display()} chỉ dành cho Giảng viên.")
                elif booking.attendees > locked_room.capacity:
                    form.add_error("attendees", f"Số người tham gia ({booking.attendees}) vượt quá sức chứa phòng {locked_room.name} ({locked_room.capacity} chỗ).")
                else:
                    if is_student:
                        local_start = timezone.localtime(booking.start_time)
                        week_start_date = local_start.date() - timedelta(days=local_start.date().weekday())
                        week_start = timezone.make_aware(datetime.combine(week_start_date, time.min))
                        week_end = week_start + timedelta(days=7)
                        student_week_count = Booking.objects.filter(
                            user=request.user,
                            start_time__gte=week_start,
                            start_time__lt=week_end,
                            status__in=Booking.ACTIVE_STATUSES,
                        ).count()
                        if student_week_count >= 3:
                            form.add_error(None, "Sinh viên chỉ được đặt tối đa 3 ca trong một tuần để đảm bảo công bằng.")
                            return render(request, "bookings/booking_form.html", {"form": form})

                    if booking.is_recurring and weeks > 1:
                        slots = []
                        conflict_msg = None
                        for w in range(weeks):
                            sw = booking.start_time + timedelta(weeks=w)
                            ew = booking.end_time + timedelta(weeks=w)
                            if Booking.find_conflicts(locked_room, sw, ew).exists():
                                conflict_msg = f"Phòng đã có người đặt vào tuần thứ {w + 1} ({timezone.localtime(sw):%d/%m/%Y})."
                                break
                            slots.append((sw, ew))
                        if conflict_msg:
                            form.add_error(None, conflict_msg)
                        else:
                            base_purpose = booking.purpose
                            booking.purpose = f"{base_purpose} (Tuần 1/{weeks})"
                            booking.start_time, booking.end_time = slots[0]
                            booking.save()
                            for idx, (sw, ew) in enumerate(slots[1:], start=2):
                                Booking.objects.create(
                                    room=locked_room,
                                    user=request.user,
                                    purpose=f"{base_purpose} (Tuần {idx}/{weeks})",
                                    attendees=booking.attendees,
                                    start_time=sw,
                                    end_time=ew,
                                    status=Booking.Status.PENDING,
                                    is_recurring=True,
                                    recurring_weeks=weeks,
                                    parent_booking=booking,
                                )
                            messages.success(request, f"Đã gửi chuỗi đặt phòng {weeks} tuần, vui lòng chờ duyệt.")
                            return redirect("dashboard")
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
    form.user = request.user
    if form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, "Đã đăng ký vào hàng chờ. Khi phòng trống, bạn sẽ thấy thông báo ở trang chủ.")
        return redirect("dashboard")
    for err_list in form.errors.values():
        for err in err_list:
            messages.error(request, err)
    booking_form = BookingForm(request.POST)
    return render(request, "bookings/booking_form.html", {"form": booking_form})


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
    """Cung cấp dữ liệu phòng, lịch đặt, xung đột, hàng chờ và thống kê thực tế từ Database."""
    auto_cancel_no_show_bookings()
    is_admin = _is_admin_user(request.user)
    rooms = Room.objects.all().order_by("name")
    rooms_data = []

    coord_map = {
        'A101': (-11.2, -8.4, 'A'), 'A102': (-11.2, -2.8, 'A'),
        'A103': (-11.2, 2.8, 'A'),  'A201': (-11.2, 8.4, 'A'),
        'B201': (-5.6, -8.4, 'B'),  'B202': (-5.6, -2.8, 'B'),
        'B203': (-5.6, 2.8, 'B'),   'B204': (-5.6, 8.4, 'B'),
        'B301': (0.0, -8.4, 'B'),   'C301': (0.0, -2.8, 'C'),
        'C302': (0.0, 2.8, 'C'),    'C303': (0.0, 8.4, 'C'),
        'C304': (5.6, -8.4, 'C'),   'C305': (5.6, -2.8, 'C'),
        'D401': (5.6, 2.8, 'D'),    'D402': (5.6, 8.4, 'D'),
        'D403': (11.2, -5.6, 'D'),  'E501': (11.2, 2.8, 'E'),
    }

    price_map = {
        'A101': 150000, 'A102': 130000, 'A103': 180000, 'A201': 260000,
        'B201': 300000, 'B202': 250000, 'B203': 320000, 'B204': 280000, 'B301': 380000,
        'C301': 500000, 'C302': 220000, 'C303': 160000, 'C304': 350000, 'C305': 600000,
        'D401': 340000, 'D402': 420000, 'D403': 240000, 'E501': 450000,
    }

    extra_idx = 0
    for r in rooms:
        code = _room_code(r)
        if code in coord_map:
            x, z, building = coord_map[code]
        else:
            col = extra_idx % 5
            row = extra_idx // 5
            x = (col - 2) * 5.6
            z = 14.0 + row * 5.6
            building = code[0] if code and code[0].isalpha() else 'D'
            extra_idx += 1

        eq_list = []
        eq_lower = (r.equipment or "").lower()
        if 'pc' in eq_lower or 'máy tính' in eq_lower or 'rtx' in eq_lower:
            eq_list.append('pc')
        if 'chiếu' in eq_lower or 'projector' in eq_lower or 'led 4k' in eq_lower:
            eq_list.append('pj')
        if 'hòa' in eq_lower or 'hoà' in eq_lower or 'ac' in eq_lower:
            eq_list.append('ac')
        if not eq_list:
            eq_list = ['pj', 'ac']

        rooms_data.append({
            'id': r.id,
            'c': code,
            'n': r.name,
            'b': building,
            'room_type': r.room_type,
            'room_type_display': r.get_room_type_display(),
            'cap': r.capacity,
            'eq': eq_list,
            'equipment_text': r.equipment,
            'description': r.description,
            'image_url': r.image_url,
            'is_active': r.is_active,
            'maint': not r.is_active,
            'x': x,
            'z': z,
            'w': 4.4,
            'd': 4.4,
            'h': round(0.7 + min(r.capacity, 150) / 150.0 * 1.7, 2),
            's': 'free' if r.is_active else 'maint',
            'loc': r.location or f"Tòa {building}",
            'p': price_map.get(code, 250000 if r.room_type == Room.RoomType.LAB else 180000),
        })

    bookings = list(
        Booking.objects.select_related('room', 'user', 'user__profile')
        .exclude(status=Booking.Status.CANCELLED)
        .order_by('-start_time')
    )
    active_bookings = [
        b for b in bookings
        if b.status in (Booking.Status.PENDING, Booking.Status.APPROVED)
    ]

    # Map conflicts across active (PENDING + APPROVED) bookings on the same room
    conflict_map = {b.id: [] for b in active_bookings}
    for i, b1 in enumerate(active_bookings):
        for b2 in active_bookings[i + 1:]:
            if b1.room_id == b2.room_id and b1.start_time < b2.end_time and b1.end_time > b2.start_time:
                conflict_map[b1.id].append(b2.id)
                conflict_map[b2.id].append(b1.id)

    now = timezone.now()
    bookings_data = []
    for b in bookings:
        code = _room_code(b.room)
        local_start = timezone.localtime(b.start_time)
        local_end = timezone.localtime(b.end_time)
        f_hour = local_start.hour + (local_start.minute / 60.0)
        t_hour = local_end.hour + (local_end.minute / 60.0)
        if t_hour <= f_hour:
            t_hour = min(22.0, f_hour + 2.0)

        u_profile = getattr(b.user, 'profile', None)
        u_role = u_profile.role if u_profile else ('admin' if b.user.is_staff or b.user.is_superuser else 'student')
        c_ids = conflict_map.get(b.id, [])
        rate = price_map.get(code, 250000 if b.room.room_type == Room.RoomType.LAB else 180000)

        bookings_data.append({
            'id': b.id,
            'room_id': b.room_id,
            'r': code,
            'room_name': b.room.name,
            'd': local_start.weekday(),
            'date': local_start.strftime('%Y-%m-%d'),
            'start_iso': local_start.strftime('%d/%m/%Y %H:%M'),
            'end_iso': local_end.strftime('%H:%M'),
            'f': round(f_hour, 2),
            't': round(t_hour, 2),
            'n': b.purpose or f"Đặt phòng ({b.user.first_name or b.user.username})",
            'u': b.user.username,
            'user_name': b.user.first_name or b.user.username,
            'user_role': u_role,
            'attendees': b.attendees,
            'is_recurring': b.is_recurring,
            'recurring_weeks': b.recurring_weeks,
            'checked_in': bool(b.checked_in_at),
            'checked_in_at': timezone.localtime(b.checked_in_at).strftime('%H:%M %d/%m') if b.checked_in_at else None,
            'is_no_show': bool(b.status == Booking.Status.APPROVED and not b.checked_in_at and b.end_time < now),
            'reject_reason': b.reject_reason,
            'has_conflict': len(c_ids) > 0,
            'conflict_ids': c_ids,
            'tot': int(round((t_hour - f_hour) * rate)),
            'st': 'ok' if b.status == Booking.Status.APPROVED else ('awaiting' if b.status == Booking.Status.PENDING else b.status)
        })

    user_info = None
    users_list = []
    waitlist_data = []
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        role = profile.role if profile else ('admin' if request.user.is_staff or request.user.is_superuser else 'student')
        user_info = {
            'username': request.user.username,
            'name': request.user.first_name or request.user.username,
            'role': role,
            'is_admin': is_admin,
            'email': request.user.email
        }
        if is_admin:
            for u in User.objects.all().select_related('profile').order_by('-date_joined'):
                p = getattr(u, 'profile', None)
                u_role = p.role if p else ('admin' if u.is_superuser or u.is_staff else 'student')
                u_bookings = list(u.bookings.select_related('room').all())
                approved_spent = 0
                no_show_cnt = 0
                approved_cnt = 0
                for ub_item in u_bookings:
                    if ub_item.status == Booking.Status.APPROVED:
                        approved_cnt += 1
                        u_code = _room_code(ub_item.room)
                        u_rate = price_map.get(u_code, 250000 if ub_item.room.room_type == Room.RoomType.LAB else 180000)
                        hrs = max(0, (ub_item.end_time - ub_item.start_time).total_seconds() / 3600.0)
                        approved_spent += int(round(hrs * u_rate))
                        if not ub_item.checked_in_at and ub_item.end_time < now:
                            no_show_cnt += 1
                users_list.append({
                    'id': u.id,
                    'username': u.username,
                    'name': u.first_name or u.username,
                    'email': u.email,
                    'role': u_role,
                    'is_active': u.is_active,
                    'is_superuser': u.is_superuser,
                    'is_staff': u.is_staff,
                    'date_joined': timezone.localtime(u.date_joined).strftime('%d/%m/%Y'),
                    'bookings_count': len([x for x in u_bookings if x.status != Booking.Status.CANCELLED]),
                    'approved_count': approved_cnt,
                    'no_show_count': no_show_cnt,
                    'total_spent': approved_spent
                })

            for w in Waitlist.objects.select_related('room', 'user').order_by('-created_at')[:50]:
                ls = timezone.localtime(w.start_time)
                le = timezone.localtime(w.end_time)
                waitlist_data.append({
                    'id': w.id,
                    'room_id': w.room_id,
                    'room_code': _room_code(w.room),
                    'room_name': w.room.name,
                    'username': w.user.username,
                    'user_name': w.user.first_name or w.user.username,
                    'purpose': w.purpose or 'Đăng ký hàng chờ',
                    'start_iso': ls.strftime('%d/%m/%Y %H:%M'),
                    'end_iso': le.strftime('%H:%M'),
                    'notified': w.notified,
                    'available': not Booking.find_conflicts(w.room, w.start_time, w.end_time).exists(),
                })

    weekly_summary = generate_weekly_summary() if is_admin else None

    resp = JsonResponse({
        'rooms': rooms_data,
        'bookings': bookings_data,
        'user': user_info,
        'users': users_list,
        'waitlist': waitlist_data,
        'weekly_summary': weekly_summary,
    })
    resp['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return resp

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
            is_admin = _is_admin_user(user)
            return JsonResponse({
                'success': True,
                'message': 'Đăng nhập thành công!',
                'redirect_url': '/nexus/' if is_admin else '/dashboard/',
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
        if role_choice not in [Profile.Role.STUDENT, Profile.Role.TEACHER]:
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
            'redirect_url': '/dashboard/',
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
    if _is_admin_user(request.user):
        return JsonResponse({'success': False, 'message': 'Tài khoản Quản trị viên dùng để điều hành & điều phối toàn trường, không tự đặt phòng cá nhân.'}, status=403)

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
            room = _resolve_room(data.get('room_id'), room_code)
            if not room:
                return JsonResponse({'success': False, 'message': f'Không tìm thấy phòng {room_code}!'}, status=404)
            locked_room = Room.objects.select_for_update().get(pk=room.pk)

            if not locked_room.is_active:
                return JsonResponse({'success': False, 'message': f'Phòng {locked_room.name} đang trong trạng thái bảo trì!'}, status=400)

            # Kiểm tra loại phòng đối với sinh viên (chỉ được đặt Phòng học; Lab & Phòng họp chỉ dành cho GV)
            if is_student and locked_room.room_type != Room.RoomType.CLASSROOM:
                return JsonResponse({
                    'success': False,
                    'message': f'Từ chối: Sinh viên chỉ có thể đặt Phòng học! {locked_room.get_room_type_display()} chỉ dành cho Giảng viên.'
                }, status=403)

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

def _require_admin_json(request):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Chưa đăng nhập'}, status=401)
    if not _is_admin_user(request.user):
        return JsonResponse({'success': False, 'message': 'Không có quyền quản trị'}, status=403)
    return None


@csrf_exempt
def api_nexus_admin_room_create(request):
    """Tạo phòng học / phòng lab mới trong Database."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        room_type = data.get('room_type', Room.RoomType.LAB)
        if room_type not in [Room.RoomType.CLASSROOM, Room.RoomType.LAB, Room.RoomType.MEETING]:
            room_type = Room.RoomType.LAB
        location = data.get('location', '').strip()
        capacity = int(data.get('capacity', 30) or 30)
        equipment = data.get('equipment', '').strip()
        description = data.get('description', '').strip()
        image_url = data.get('image_url', '').strip()
        is_active = bool(data.get('is_active', True))

        if not name:
            return JsonResponse({'success': False, 'message': 'Vui lòng nhập tên phòng / mã phòng'}, status=400)
        if capacity < 1:
            return JsonResponse({'success': False, 'message': 'Sức chứa phải lớn hơn 0'}, status=400)
        if Room.objects.filter(name__iexact=name).exists():
            return JsonResponse({'success': False, 'message': f'Phòng "{name}" đã tồn tại!'}, status=400)

        room = Room.objects.create(
            name=name,
            room_type=room_type,
            location=location,
            capacity=capacity,
            equipment=equipment,
            description=description,
            image_url=image_url,
            is_active=is_active,
        )
        return JsonResponse({
            'success': True,
            'message': f'Đã thêm phòng {room.name} thành công!',
            'room_id': room.id
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_room_update(request):
    """Cập nhật thông tin phòng học / phòng lab trong Database."""
    err = _require_admin_json(request)
    if err:
        return err
    try:
        data = json.loads(request.body)
        room_code = data.get('room_code', '').strip()
        room_id = data.get('room_id')
        room = _resolve_room(room_id, room_code)
        if not room:
            return JsonResponse({'success': False, 'message': f'Không tìm thấy phòng {room_code or room_id}'}, status=404)

        name = data.get('name')
        room_type = data.get('room_type')
        capacity = data.get('capacity')
        location = data.get('location')
        equipment = data.get('equipment')
        description = data.get('description')
        image_url = data.get('image_url')
        is_active = data.get('is_active')

        if name is not None and str(name).strip():
            new_name = str(name).strip()
            if Room.objects.filter(name__iexact=new_name).exclude(pk=room.pk).exists():
                return JsonResponse({'success': False, 'message': f'Tên phòng "{new_name}" đã tồn tại!'}, status=400)
            room.name = new_name
        if room_type in [Room.RoomType.CLASSROOM, Room.RoomType.LAB, Room.RoomType.MEETING]:
            room.room_type = room_type
        if capacity is not None:
            room.capacity = max(1, int(capacity))
        if location is not None:
            room.location = str(location).strip()
        if equipment is not None:
            if isinstance(equipment, list):
                eq_map = {'pc': 'PC cấu hình cao', 'pj': 'Máy chiếu', 'ac': 'Điều hoà'}
                room.equipment = ', '.join(eq_map.get(e, e) for e in equipment)
            else:
                room.equipment = str(equipment).strip()
        if description is not None:
            room.description = str(description).strip()
        if image_url is not None:
            room.image_url = str(image_url).strip()
        if is_active is not None:
            room.is_active = bool(is_active)
        room.save()
        return JsonResponse({'success': True, 'message': f'Đã cập nhật phòng {room.name} vào Database!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_room_delete(request):
    """Xóa phòng học / phòng lab khỏi Database."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        room_id = data.get('room_id')
        room = get_object_or_404(Room, pk=room_id)
        name = room.name
        room.delete()
        return JsonResponse({'success': True, 'message': f'Đã xóa phòng {name} thành công!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_booking_resolve_conflict(request):
    """Duyệt 1 đơn ưu tiên và tự động từ chối các đơn chờ duyệt bị trùng lịch."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        reject_reason = data.get('reason', '').strip()
        with transaction.atomic():
            winner = get_object_or_404(Booking.objects.select_for_update(), pk=booking_id)
            if winner.status != Booking.Status.PENDING:
                return JsonResponse({'success': False, 'message': 'Đơn này không ở trạng thái chờ duyệt.'}, status=400)

            approved_conflicts = Booking.find_conflicts(
                winner.room, winner.start_time, winner.end_time, exclude_pk=winner.pk
            ).filter(status=Booking.Status.APPROVED)
            if approved_conflicts.exists():
                return JsonResponse({
                    'success': False,
                    'message': 'Không thể duyệt: khung giờ này đã có đơn được duyệt trước đó!'
                }, status=400)

            pending_conflicts = list(
                Booking.find_conflicts(
                    winner.room, winner.start_time, winner.end_time, exclude_pk=winner.pk
                ).filter(status=Booking.Status.PENDING).select_for_update()
            )

            winner.status = Booking.Status.APPROVED
            winner.approver = request.user
            winner.save()

            auto_reason = reject_reason or f"Phòng {winner.room.name} đã được điều phối ưu tiên cho đơn #{winner.id} ({winner.user.first_name or winner.user.username}) trong cùng khung giờ."
            for loser in pending_conflicts:
                loser.status = Booking.Status.REJECTED
                loser.reject_reason = auto_reason
                loser.approver = request.user
                loser.save()

            return JsonResponse({
                'success': True,
                'message': f'Đã duyệt đơn #{winner.id} và tự động từ chối {len(pending_conflicts)} đơn trùng lịch!'
            })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_booking_reassign(request):
    """Điều chuyển đơn đặt sang phòng trống tương đương và duyệt ngay (tuỳ chọn)."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        target_room_id = data.get('target_room_id')
        auto_approve = bool(data.get('auto_approve', True))
        with transaction.atomic():
            booking = get_object_or_404(Booking.objects.select_for_update(), pk=booking_id)
            target_room = get_object_or_404(Room.objects.select_for_update(), pk=target_room_id)
            if not target_room.is_active:
                return JsonResponse({'success': False, 'message': f'Phòng {target_room.name} đang bảo trì!'}, status=400)
            if booking.attendees > target_room.capacity:
                return JsonResponse({
                    'success': False,
                    'message': f'Sức chứa {target_room.name} ({target_room.capacity}) nhỏ hơn số người ({booking.attendees})!'
                }, status=400)
            if Booking.find_conflicts(target_room, booking.start_time, booking.end_time, exclude_pk=booking.pk).exists():
                return JsonResponse({'success': False, 'message': f'Phòng {target_room.name} cũng bị trùng lịch trong khung giờ này!'}, status=400)

            old_room = booking.room
            booking.room = target_room
            if auto_approve and booking.status == Booking.Status.PENDING:
                booking.status = Booking.Status.APPROVED
                booking.approver = request.user
            booking.save()
            notify_waitlist(old_room)
            return JsonResponse({
                'success': True,
                'message': f'Đã điều chuyển đơn #{booking.id} sang {target_room.name}' + (' và duyệt!' if auto_approve else '!')
            })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_booking_checkin(request):
    """Admin xác nhận check-in hộ hoặc kết thúc sớm ca sử dụng để nhả phòng."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        action = data.get('action', 'checkin')
        booking = get_object_or_404(Booking, pk=booking_id)
        if action == 'release':
            now = timezone.now()
            if booking.end_time > now and booking.start_time <= now:
                booking.end_time = now
                booking.save(update_fields=['end_time'])
                notify_waitlist(booking.room)
                return JsonResponse({'success': True, 'message': f'Đã kết thúc sớm và nhả phòng {booking.room.name}!'})
            return JsonResponse({'success': False, 'message': 'Ca này không đang diễn ra.'}, status=400)
        if booking.status != Booking.Status.APPROVED:
            return JsonResponse({'success': False, 'message': 'Chỉ check-in được đơn đã duyệt!'}, status=400)
        if booking.checked_in_at:
            return JsonResponse({'success': False, 'message': 'Đơn này đã check-in rồi.'}, status=400)
        booking.checked_in_at = timezone.now()
        booking.save(update_fields=['checked_in_at'])
        return JsonResponse({'success': True, 'message': f'Đã xác nhận Check-in cho đơn #{booking.id}!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_booking_bulk_approve(request):
    """Duyệt nhanh toàn bộ đơn chờ không bị xung đột."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        approved_cnt = 0
        skipped_cnt = 0
        with transaction.atomic():
            pending_qs = Booking.objects.filter(status=Booking.Status.PENDING).select_for_update().order_by('start_time')
            for b in pending_qs:
                has_conflict = Booking.find_conflicts(
                    b.room, b.start_time, b.end_time, exclude_pk=b.pk
                ).exists()
                if has_conflict:
                    skipped_cnt += 1
                else:
                    b.status = Booking.Status.APPROVED
                    b.approver = request.user
                    b.save()
                    approved_cnt += 1
        return JsonResponse({
            'success': True,
            'message': f'Đã duyệt {approved_cnt} đơn hợp lệ' + (f' (bỏ qua {skipped_cnt} đơn có xung đột để xử lý riêng).' if skipped_cnt else '!')
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_user_create(request):
    """Tạo tài khoản người dùng mới từ trang quản trị."""
    err = _require_admin_json(request)
    if err:
        return err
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
    err = _require_admin_json(request)
    if err:
        return err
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
        if new_role not in [Profile.Role.STUDENT, Profile.Role.TEACHER, Profile.Role.ADMIN]:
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
def api_nexus_admin_user_toggle_active(request):
    """Khóa hoặc mở khóa tài khoản người dùng."""
    err = _require_admin_json(request)
    if err:
        return err
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        target_user = get_object_or_404(User, pk=user_id)
        if target_user.is_superuser or target_user == request.user:
            return JsonResponse({'success': False, 'message': 'Không thể khóa tài khoản này!'}, status=400)
        target_user.is_active = not target_user.is_active
        target_user.save(update_fields=['is_active'])
        state_txt = 'mở khóa' if target_user.is_active else 'khóa'
        return JsonResponse({
            'success': True,
            'message': f'Đã {state_txt} tài khoản {target_user.username}!',
            'is_active': target_user.is_active
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_user_reset_password(request):
    """Admin đặt lại mật khẩu cho giảng viên / sinh viên."""
    err = _require_admin_json(request)
    if err:
        return err
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        new_password = data.get('new_password', '')
        if len(new_password) < 6:
            return JsonResponse({'success': False, 'message': 'Mật khẩu mới phải có ít nhất 6 ký tự!'}, status=400)
        target_user = get_object_or_404(User, pk=user_id)
        if target_user.is_superuser and not request.user.is_superuser:
            return JsonResponse({'success': False, 'message': 'Không có quyền đổi mật khẩu Superuser!'}, status=403)
        target_user.set_password(new_password)
        target_user.save()
        return JsonResponse({'success': True, 'message': f'Đã đặt lại mật khẩu cho {target_user.username}!'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_nexus_admin_user_delete(request):
    """Xoá người dùng từ trang quản trị."""
    err = _require_admin_json(request)
    if err:
        return err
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


@csrf_exempt
def api_nexus_admin_reset_data(request):
    """Reset toàn bộ dữ liệu đặt phòng, hàng chờ và tài khoản, chỉ giữ lại tài khoản admin."""
    err = _require_admin_json(request)
    if err:
        return err
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'}, status=405)
    try:
        with transaction.atomic():
            deleted_waitlist = Waitlist.objects.all().delete()[0]
            deleted_bookings = Booking.objects.all().delete()[0]
            deleted_users_qs = User.objects.exclude(username='admin').exclude(pk=request.user.pk)
            deleted_users_cnt = deleted_users_qs.count()
            deleted_users_qs.delete()
        return JsonResponse({
            'success': True,
            'message': f'Đã reset xong: xóa {deleted_bookings} đơn đặt phòng, {deleted_waitlist} hàng chờ và {deleted_users_cnt} tài khoản (chỉ giữ Admin)!',
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def api_ai_recommend_rooms(request):
    """Task 5: AI gợi ý phòng theo sức chứa, thiết bị và kiểm tra lịch trống thời gian thực."""
    try:
        if request.method == 'POST':
            data = json.loads(request.body or '{}')
        else:
            data = request.GET

        query = data.get('query', '')
        attendees = data.get('attendees')
        room_type = data.get('room_type', '')
        eq = data.get('equipment', [])
        if isinstance(eq, str):
            eq = [x.strip() for x in eq.split(',') if x.strip()]

        start_dt = None
        end_dt = None
        start_str = (data.get('start_time') or '').strip()
        end_str = (data.get('end_time') or '').strip()
        if start_str and end_str:
            for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M'):
                try:
                    start_dt = timezone.make_aware(datetime.strptime(start_str, fmt))
                    end_dt = timezone.make_aware(datetime.strptime(end_str, fmt))
                    break
                except ValueError:
                    continue
        elif data.get('date') and data.get('from') and data.get('to'):
            try:
                d = datetime.strptime(str(data.get('date')).strip(), '%Y-%m-%d').date()
                start_dt = timezone.make_aware(datetime.combine(d, time(hour=int(data.get('from')), minute=0)))
                end_dt = timezone.make_aware(datetime.combine(d, time(hour=int(data.get('to')), minute=0)))
            except Exception:
                pass

        result = recommend_rooms(
            query_text=query,
            attendees=int(attendees) if attendees else None,
            equipment_codes=eq,
            room_type=room_type,
            start_time=start_dt,
            end_time=end_dt,
            user=request.user,
        )
        return JsonResponse({'success': True, **result})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


def api_ai_draft_feedback(request, pk):
    """Task 5: AI nháp lý do duyệt / từ chối dựa trên ngữ cảnh xung đột & sức chứa của đơn."""
    err = _require_admin_json(request)
    if err:
        return err
    booking = get_object_or_404(Booking.objects.select_related('room', 'user', 'user__profile'), pk=pk)
    draft = draft_approval_feedback(booking)
    return JsonResponse({'success': True, **draft})


def api_ai_weekly_summary(request):
    """Task 5: AI tổng hợp tóm tắt tuần và khuyến nghị điều phối cho Admin."""
    err = _require_admin_json(request)
    if err:
        return err
    summary = generate_weekly_summary()
    return JsonResponse({'success': True, 'summary': summary})
