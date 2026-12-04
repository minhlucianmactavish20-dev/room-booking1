import re
from datetime import datetime, time, timedelta

from django.utils import timezone

from .models import Booking, Room, Waitlist


EQUIPMENT_KEYWORDS = {
    "pc": {
        "label": "PC cấu hình cao",
        "patterns": ["pc", "máy tính", "desktop", "màn hình kép", "màn hình"],
    },
    "pj": {
        "label": "Máy chiếu",
        "patterns": ["máy chiếu", "chieu", "projector", "slide", "trình chiếu"],
    },
    "ac": {
        "label": "Điều hoà",
        "patterns": ["điều hòa", "điều hoà", "máy lạnh"],
    },
}

SPECIALTY_KEYWORDS = [
    ("iot", "IoT / Arduino / ESP32", ["iot", "nhúng", "arduino", "esp32", "oscilloscope"]),
    ("network", "Mạng & An toàn thông tin (Cisco)", ["mạng", "cisco", "router", "switch", "an toàn", "bảo mật", "security"]),
    ("ai_ds", "AI / GPU / Khoa học dữ liệu", ["ai", "trí tuệ nhân tạo", "khoa học dữ liệu", "data", "rtx", "gpu", "machine learning"]),
    ("graphics", "Đồ hoạ / Thiết kế", ["đồ họa", "đồ hoạ", "graphics", "render", "3d"]),
    ("robotics", "Robotics / Tự động hóa", ["robot", "robotics", "tự động", "cảm biến"]),
    ("vr", "Thực tế ảo VR / AR", ["vr", "ar", "thực tế ảo"]),
    ("software", "Lập trình / Phần mềm / Cloud", ["phần mềm", "cloud", "lập trình", "code", "web"]),
    ("studio", "Studio / Quay phim", ["studio", "quay phim", "camera", "đèn"]),
    ("smart_board", "Bảng tương tác thông minh", ["tương tác", "thông minh", "smart"]),
    ("audio_mic", "Âm thanh / Micro", ["âm thanh", "micro", "loa", "hội trường"]),
    ("online_meeting", "Họp trực tuyến / LED", ["trực tuyến", "hội nghị", "hội đồng", "led"]),
]


def parse_booking_query(query_text):
    """Phân tích yêu cầu ngôn ngữ tự nhiên (số người, thiết bị, chuyên môn, tòa nhà, loại phòng)."""
    raw = (query_text or "").lower().strip()

    # Loại bỏ mã phòng (vd: A101, B201, E501), tầng/tòa và giờ (vd: 8h, 14:30) trước khi tìm số người
    cleaned = re.sub(r"\b[a-z]{1,4}\d{2,4}\b", " ", raw)
    cleaned = re.sub(r"\btầng\s*\d+\b", " ", cleaned)
    cleaned = re.sub(r"\b\d{1,2}\s*[:h]\s*\d{0,2}\b", " ", cleaned)
    cleaned = re.sub(r"\b\d+\s*(?:tuần|ngày|giờ|tiếng|phút)\b", " ", cleaned)

    attendees = None
    cap_match = re.search(
        r"\b(\d{1,3})\s*(?:người|chỗ|chổ|sv|sinh viên|học sinh|bạn|máy|ghế|thành viên)\b",
        cleaned,
    )
    if cap_match:
        val = int(cap_match.group(1))
        if 1 <= val <= 500:
            attendees = val
    else:
        num_match = re.search(r"\b(\d{1,3})\b", cleaned)
        if num_match:
            val = int(num_match.group(1))
            if 1 <= val <= 500:
                attendees = val

    eq_codes = []
    for code, cfg in EQUIPMENT_KEYWORDS.items():
        if any(re.search(r"\b" + re.escape(p) + r"\b", raw) if len(p) <= 3 else (p in raw) for p in cfg["patterns"]):
            eq_codes.append(code)

    specialty_hits = []
    for key, label, patterns in SPECIALTY_KEYWORDS:
        if any((re.search(r"\b" + re.escape(p) + r"\b", raw) if len(p) <= 3 else (p in raw)) for p in patterns):
            specialty_hits.append((key, label, patterns))

    room_type = ""
    if any(k in raw for k in ["lab", "thực hành", "máy tính", "iot", "robot", "vr", "mạng"]):
        room_type = Room.RoomType.LAB
    elif any(k in raw for k in ["họp", "meeting", "hội đồng", "seminar", "studio"]):
        room_type = Room.RoomType.MEETING
    elif any(k in raw for k in ["giảng đường", "phòng học", "lý thuyết"]):
        room_type = Room.RoomType.CLASSROOM

    b_match = re.search(r"\btòa\s*([a-e])\b", raw)
    building = b_match.group(1).upper() if b_match else ""

    return {
        "attendees": attendees,
        "equipment": eq_codes,
        "specialties": specialty_hits,
        "room_type": room_type,
        "building": building,
    }


def _room_has_eq(room, eq_code):
    eq_lower = (room.equipment or "").lower()
    if eq_code == "pc":
        return any(k in eq_lower for k in ["pc", "máy tính", "rtx", "kit"])
    if eq_code == "pj":
        return any(k in eq_lower for k in ["chiếu", "projector", "led 4k"])
    if eq_code == "ac":
        return any(k in eq_lower for k in ["hòa", "hoà", "ac", "máy lạnh"])
    return eq_code in eq_lower


def recommend_rooms(
    query_text="",
    attendees=None,
    equipment_codes=None,
    room_type="",
    start_time=None,
    end_time=None,
    user=None,
):
    """AI chấm điểm và gợi ý các phòng phù hợp nhất theo sức chứa, thiết bị, chuyên môn & lịch trống DB."""
    parsed = parse_booking_query(query_text)
    # Ưu tiên số người trích xuất trực tiếp từ câu yêu cầu; chỉ fallback về form nếu câu không ghi số
    if parsed["attendees"] is not None:
        req_cap = parsed["attendees"]
    elif attendees is not None and int(attendees) > 0:
        req_cap = int(attendees)
    else:
        req_cap = None

    req_eq = list(dict.fromkeys(list(equipment_codes or []) + parsed["equipment"]))
    req_specs = parsed["specialties"]
    req_type = room_type or parsed["room_type"]
    req_building = parsed["building"]

    is_student = False
    if user and user.is_authenticated:
        profile = getattr(user, "profile", None)
        is_student = bool(profile and profile.is_student and not (user.is_staff or user.is_superuser))

    now = timezone.now()
    rooms = Room.objects.filter(is_active=True).order_by("capacity", "name")
    candidates = []

    for r in rooms:
        if is_student and r.room_type != Room.RoomType.CLASSROOM:
            continue

        haystack = f"{r.name} {r.location} {r.equipment} {r.description}".lower()
        score = 50
        reasons = []
        warnings = []
        fits_capacity = True
        eq_match_count = 0

        # 1. Đánh giá sức chứa thực tế
        if req_cap is not None:
            if r.capacity >= req_cap:
                waste = r.capacity - req_cap
                # Phòng vừa khít hoặc dư hợp lý được cộng điểm cao nhất
                cap_bonus = max(8, 28 - int(waste / 4))
                score += cap_bonus
                reasons.append(f"Đủ {req_cap}/{r.capacity} chỗ")
            else:
                fits_capacity = False
                deficit = req_cap - r.capacity
                score -= min(45, 25 + deficit)
                warnings.append(f"Không đủ chỗ ({r.capacity}/{req_cap} người)")
        else:
            reasons.append(f"Sức chứa {r.capacity} chỗ")

        # 2. Đánh giá thiết bị cơ bản
        if req_eq:
            matched_eq = [EQUIPMENT_KEYWORDS[e]["label"] for e in req_eq if _room_has_eq(r, e)]
            missing_eq = [EQUIPMENT_KEYWORDS[e]["label"] for e in req_eq if not _room_has_eq(r, e)]
            eq_match_count += len(matched_eq)
            if matched_eq:
                score += int((len(matched_eq) / len(req_eq)) * 20)
                reasons.append("Có " + ", ".join(matched_eq))
            if missing_eq:
                score -= 18 * len(missing_eq)
                warnings.append("Thiếu " + ", ".join(missing_eq))

        # 3. Đánh giá chuyên môn Lab / thiết bị đặc thù từ DB thực tế
        if req_specs:
            matched_specs = []
            missing_specs = []
            for _key, label, patterns in req_specs:
                if any(p in haystack for p in patterns):
                    matched_specs.append(label)
                    eq_match_count += 2
                else:
                    missing_specs.append(label)
            if matched_specs:
                score += 22
                reasons.append("Phù hợp chuyên môn: " + ", ".join(matched_specs))
            if missing_specs:
                score -= 12 * len(missing_specs)
                warnings.append("Không chuyên về " + ", ".join(missing_specs))

        # 4. Loại phòng & Tòa nhà
        if req_type:
            if r.room_type == req_type:
                score += 10
                reasons.append(f"Đúng loại {r.get_room_type_display()}")
            else:
                score -= 10
        if req_building:
            if f"tòa {req_building.lower()}" in (r.location or "").lower() or r.name.lower().endswith(req_building.lower()):
                score += 8
                reasons.append(f"Thuộc Tòa {req_building}")
            else:
                score -= 8

        # 5. Kiểm tra lịch trống thực tế trên DB
        has_conflict = False
        conflict_info = ""
        if start_time and end_time and end_time > start_time:
            conflicts = Booking.find_conflicts(r, start_time, end_time)
            if conflicts.exists():
                has_conflict = True
                c0 = conflicts.first()
                ls = timezone.localtime(c0.start_time)
                le = timezone.localtime(c0.end_time)
                score -= 32
                conflict_info = f"Trùng lịch {ls:%H:%M}-{le:%H:%M} ({c0.purpose})"
                warnings.append(conflict_info)
            else:
                score += 14
                reasons.append("Trống hoàn toàn khung giờ yêu cầu")
        else:
            live_now = Booking.objects.filter(
                room=r, status=Booking.Status.APPROVED, start_time__lte=now, end_time__gt=now
            ).first()
            if live_now:
                le = timezone.localtime(live_now.end_time)
                reasons.append(f"Đang có lớp đến {le:%H:%M}")
            else:
                score += 6
                reasons.append("Đang trống hiện tại")

        if not fits_capacity:
            final_score = max(10, min(39, score))
        else:
            final_score = max(20, min(99, score))

        candidates.append({
            "id": r.id,
            "name": r.name,
            "room_type": r.room_type,
            "room_type_display": r.get_room_type_display(),
            "capacity": r.capacity,
            "location": r.location or "Khuôn viên trường",
            "equipment": r.equipment or "Trang thiết bị chuẩn",
            "score": final_score,
            "fits_capacity": fits_capacity,
            "is_available": not has_conflict,
            "conflict_info": conflict_info,
            "reasons": reasons,
            "warnings": warnings,
            "_eq_hits": eq_match_count,
        })

    candidates.sort(
        key=lambda x: (x["fits_capacity"], x["is_available"], x["_eq_hits"], x["score"], -x["capacity"]),
        reverse=True,
    )
    for c in candidates:
        c.pop("_eq_hits", None)

    parsed_labels = [EQUIPMENT_KEYWORDS[e]["label"] for e in req_eq if e in EQUIPMENT_KEYWORDS]
    parsed_labels += [lbl for _, lbl, _ in req_specs]

    return {
        "parsed": {
            "attendees": req_cap,
            "equipment": parsed_labels,
            "room_type": req_type,
            "building": req_building,
        },
        "recommendations": candidates[:4],
    }


def draft_approval_feedback(booking):
    """AI phân tích ngữ cảnh đơn đặt phòng và nháp sẵn lý do duyệt / từ chối."""
    room = booking.room
    user = booking.user
    profile = getattr(user, "profile", None)
    role_label = "Giảng viên" if (profile and profile.is_teacher) else ("Quản trị" if (profile and profile.is_admin) else "Sinh viên")

    ls = timezone.localtime(booking.start_time)
    le = timezone.localtime(booking.end_time)
    time_str = f"{ls:%H:%M}–{le:%H:%M} ngày {ls:%d/%m/%Y}"

    approved_conflicts = list(
        Booking.find_conflicts(room, booking.start_time, booking.end_time, exclude_pk=booking.pk)
        .filter(status=Booking.Status.APPROVED)
        .select_related("user")
    )
    pending_conflicts = list(
        Booking.find_conflicts(room, booking.start_time, booking.end_time, exclude_pk=booking.pk)
        .filter(status=Booking.Status.PENDING)
        .select_related("user", "user__profile")
    )

    now = timezone.now()
    no_show_count = Booking.objects.filter(
        user=user,
        status=Booking.Status.APPROVED,
        checked_in_at__isnull=True,
        end_time__lt=now,
    ).count()

    is_student_requester = bool(profile and profile.is_student and not (user.is_staff or user.is_superuser))
    alt_rooms = []
    for cand in Room.objects.filter(is_active=True, capacity__gte=booking.attendees).exclude(pk=room.pk):
        if is_student_requester and cand.room_type != Room.RoomType.CLASSROOM:
            continue
        if not Booking.find_conflicts(cand, booking.start_time, booking.end_time).exists():
            alt_rooms.append(cand.name)

    alt_hint = f" Đề xuất chuyển sang phòng trống: {', '.join(alt_rooms[:2])}." if alt_rooms else ""

    issues = []
    if is_student_requester and room.room_type != Room.RoomType.CLASSROOM:
        issues.append(f"Sinh viên chỉ được đặt Phòng học ({room.get_room_type_display()} chỉ dành cho Giảng viên)")
    if not room.is_active:
        issues.append(f"Phòng {room.name} đang ở trạng thái bảo trì")
    if booking.attendees > room.capacity:
        issues.append(f"Số người ({booking.attendees}) vượt quá sức chứa {room.name} ({room.capacity} chỗ)")
    if approved_conflicts:
        c0 = approved_conflicts[0]
        issues.append(f"Trùng lịch đã duyệt của {c0.user.first_name or c0.user.username} ({c0.purpose})")

    teacher_competing = any(
        getattr(c.user, "profile", None) and c.user.profile.is_teacher
        for c in pending_conflicts
    )
    if pending_conflicts and not (profile and profile.is_teacher) and teacher_competing:
        issues.append("Có đơn chờ ưu tiên từ Giảng viên trong cùng khung giờ")

    if issues:
        recommended_action = "reject"
        summary = "Phát hiện vấn đề: " + "; ".join(issues)
        reject_draft = f"Từ chối yêu cầu đặt {room.name} ({time_str}) vì: {'; '.join(issues)}.{alt_hint}"
        approve_draft = f"Duyệt có lưu ý cho {user.first_name or user.username} ({role_label}) sử dụng {room.name} lúc {time_str}."
    else:
        recommended_action = "approve"
        extra_note = ""
        if pending_conflicts:
            extra_note = f" (Lưu ý: có {len(pending_conflicts)} đơn chờ khác trùng giờ cần xử lý)"
        if no_show_count:
            extra_note += f" (Người đặt từng vắng mặt {no_show_count} lần — nhắc quét QR đúng giờ)"
        summary = f"Hợp lệ: {booking.attendees}/{room.capacity} chỗ, không trùng đơn đã duyệt{extra_note}."
        approve_draft = (
            f"Đã duyệt {room.name} cho {user.first_name or user.username} ({role_label}) "
            f"khung giờ {time_str} ({booking.attendees} người). Vui lòng quét mã QR check-in trong 30 phút đầu ca."
        )
        reject_draft = (
            f"Từ chối đơn đặt {room.name} ({time_str}) để ưu tiên điều phối cho lịch giảng dạy / bảo trì đột xuất.{alt_hint}"
        )

    return {
        "booking_id": booking.id,
        "recommended_action": recommended_action,
        "summary": summary,
        "approve_draft": approve_draft,
        "reject_draft": reject_draft,
        "alt_rooms": alt_rooms[:3],
        "no_show_count": no_show_count,
    }


def generate_weekly_summary(ref_date=None):
    """Tạo báo cáo tóm tắt tuần tự động cho Ban quản trị trường học."""
    today = ref_date or timezone.localdate()
    monday = today - timedelta(days=today.weekday())
    next_monday = monday + timedelta(days=7)
    prev_monday = monday - timedelta(days=7)

    week_start = timezone.make_aware(datetime.combine(monday, time.min))
    week_end = timezone.make_aware(datetime.combine(next_monday, time.min))
    prev_start = timezone.make_aware(datetime.combine(prev_monday, time.min))
    now = timezone.now()

    qs = Booking.objects.filter(start_time__gte=week_start, start_time__lt=week_end).select_related("room", "user")
    bookings = list(qs)
    prev_total = Booking.objects.filter(start_time__gte=prev_start, start_time__lt=week_start).count()

    total = len(bookings)
    approved = [b for b in bookings if b.status == Booking.Status.APPROVED]
    pending = [b for b in bookings if b.status == Booking.Status.PENDING]
    rejected = [b for b in bookings if b.status == Booking.Status.REJECTED]
    cancelled = [b for b in bookings if b.status == Booking.Status.CANCELLED]

    checked_in = sum(1 for b in approved if b.checked_in_at)
    past_approved = [b for b in approved if b.end_time < now]
    no_show = sum(1 for b in past_approved if not b.checked_in_at)
    total_hours = round(sum((b.end_time - b.start_time).total_seconds() / 3600.0 for b in approved), 1)

    room_counts = {}
    for b in approved:
        room_counts[b.room.name] = room_counts.get(b.room.name, 0) + 1
    top_room = max(room_counts.items(), key=lambda x: x[1]) if room_counts else None

    hour_counts = {}
    for b in approved:
        h = timezone.localtime(b.start_time).hour
        hour_counts[h] = hour_counts.get(h, 0) + 1
    peak_hour = max(hour_counts.items(), key=lambda x: x[1]) if hour_counts else None

    active_week = [b for b in bookings if b.status in Booking.ACTIVE_STATUSES]
    conflict_pairs = 0
    for i, b1 in enumerate(active_week):
        for b2 in active_week[i + 1:]:
            if b1.room_id == b2.room_id and b1.start_time < b2.end_time and b1.end_time > b2.start_time:
                conflict_pairs += 1

    waitlist_count = Waitlist.objects.filter(start_time__gte=week_start, start_time__lt=week_end).count()
    maint_rooms = list(Room.objects.filter(is_active=False).values_list("name", flat=True))

    delta = total - prev_total
    trend_txt = f"tăng {delta} lượt" if delta > 0 else (f"giảm {abs(delta)} lượt" if delta < 0 else "giữ ổn định")

    highlights = [
        f"Tuần {monday:%d/%m} – {(next_monday - timedelta(days=1)):%d/%m/%Y} ghi nhận {total} lượt đặt phòng ({trend_txt} so với tuần trước: {prev_total} lượt).",
        f"Đã duyệt {len(approved)} ca với tổng thời lượng {total_hours} giờ sử dụng; hiện còn {len(pending)} đơn chờ duyệt và {len(rejected)} đơn từ chối.",
    ]
    if top_room:
        highlights.append(f"Phòng được khai thác nhiều nhất là {top_room[0]} ({top_room[1]} ca đã duyệt).")
    if peak_hour:
        highlights.append(f"Khung giờ cao điểm bắt đầu nhiều nhất vào lúc {peak_hour[0]:02d}:00 ({peak_hour[1]} ca).")
    if past_approved:
        rate = round((len(past_approved) - no_show) / len(past_approved) * 100)
        highlights.append(f"Tỷ lệ Check-in QR đúng hạn đạt {rate}% ({no_show} ca vắng mặt không check-in).")

    advice = []
    if pending:
        advice.append(f"Cần xử lý {len(pending)} đơn đang chờ duyệt (trong đó có {conflict_pairs} cặp trùng khung giờ).")
    if waitlist_count:
        advice.append(f"Có {waitlist_count} lượt đăng ký hàng chờ — cân nhắc mở thêm ca hoặc điều chuyển sang phòng tương đương.")
    if maint_rooms:
        advice.append(f"Đang tạm khóa bảo trì: {', '.join(maint_rooms)}.")
    if not advice:
        advice.append("Hệ thống vận hành ổn định, không có xung đột tồn đọng.")

    return {
        "week_label": f"{monday:%d/%m/%Y} – {(next_monday - timedelta(days=1)):%d/%m/%Y}",
        "total": total,
        "prev_total": prev_total,
        "approved": len(approved),
        "pending": len(pending),
        "rejected": len(rejected),
        "cancelled": len(cancelled),
        "checked_in": checked_in,
        "no_show": no_show,
        "total_hours": total_hours,
        "conflict_pairs": conflict_pairs,
        "waitlist_count": waitlist_count,
        "top_room": top_room[0] if top_room else None,
        "highlights": highlights,
        "advice": advice,
    }
