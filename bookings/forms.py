from datetime import timedelta
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Booking, Room, Waitlist

DATETIME_FORMAT = "%Y-%m-%dT%H:%M"


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("room", "purpose", "attendees", "start_time", "end_time", "is_recurring", "recurring_weeks")
        widgets = {
            "start_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_FORMAT),
            "end_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_FORMAT),
            "attendees": forms.NumberInput(attrs={"min": 1}),
            "recurring_weeks": forms.NumberInput(attrs={"min": 1, "max": 16}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["room"].queryset = Room.objects.filter(is_active=True)
        self.fields["start_time"].input_formats = [DATETIME_FORMAT]
        self.fields["end_time"].input_formats = [DATETIME_FORMAT]

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")
        attendees = cleaned.get("attendees")
        if start and start < timezone.now():
            raise ValidationError("Không thể đặt phòng trong quá khứ.")
        if start and end:
            if end <= start:
                raise ValidationError("Giờ kết thúc phải sau giờ bắt đầu.")
            if end - start > timedelta(hours=4):
                raise ValidationError("Thời lượng mỗi lần đặt tối đa là 4 tiếng.")
            if start - timezone.now() > timedelta(days=30):
                raise ValidationError("Chỉ được đặt phòng trước tối đa 30 ngày.")
        if attendees is not None and attendees < 1:
            raise ValidationError("Số người tham gia phải từ 1 trở lên.")
        return cleaned


class WaitlistForm(forms.ModelForm):
    class Meta:
        model = Waitlist
        fields = ("room", "purpose", "start_time", "end_time")
        widgets = {
            "start_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_FORMAT),
            "end_time": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_FORMAT),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["room"].queryset = Room.objects.filter(is_active=True)
        self.fields["start_time"].input_formats = [DATETIME_FORMAT]
        self.fields["end_time"].input_formats = [DATETIME_FORMAT]

    def clean(self):
        cleaned = super().clean()
        room = cleaned.get("room")
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")

        if room and start and end:
            if end <= start:
                raise ValidationError("Giờ kết thúc phải sau giờ bắt đầu.")
            if start < timezone.now():
                raise ValidationError("Không thể đăng ký chờ trong quá khứ.")
            user = getattr(self, "user", None)
            if user is not None:
                profile = getattr(user, "profile", None)
                is_student = bool(profile and profile.is_student and not (user.is_staff or user.is_superuser))
                if is_student and room.room_type != Room.RoomType.CLASSROOM:
                    raise ValidationError(
                        f"Từ chối: Sinh viên chỉ có thể đặt/chờ Phòng học; {room.get_room_type_display()} chỉ dành cho Giảng viên."
                    )
            if user is not None and Waitlist.objects.filter(
                user=user, room=room, start_time__lt=end, end_time__gt=start, notified=False
            ).exists():
                raise ValidationError("Bạn đã đăng ký chờ phòng này trong khung giờ trùng với yêu cầu này.")
            if not Booking.find_conflicts(room, start, end).exists():
                raise ValidationError(
                    "Phòng đang trống trong khung giờ này, hãy bấm 'Gửi yêu cầu đặt phòng' để đặt trực tiếp."
                )
        return cleaned