import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Profile
from bookings.models import Booking, Room


class RoleRoutingAndAdminApiTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin_test", "admin@test.edu", "admin123")
        self.admin.profile.role = Profile.Role.ADMIN
        self.admin.profile.save()

        self.teacher = User.objects.create_user("gv_test", "gv@test.edu", "gv123456", first_name="ThS. An")
        self.teacher.profile.role = Profile.Role.TEACHER
        self.teacher.profile.save()

        self.student = User.objects.create_user("sv_test", "sv@test.edu", "sv123456", first_name="SV Bình")
        self.student.profile.role = Profile.Role.STUDENT
        self.student.profile.save()

        self.lab1 = Room.objects.create(
            name="Lab AI B201",
            room_type=Room.RoomType.LAB,
            location="Tòa B, tầng 2",
            capacity=30,
            equipment="PC cấu hình cao, Máy chiếu",
            is_active=True,
        )
        self.lab2 = Room.objects.create(
            name="Lab Đồ hoạ C304",
            room_type=Room.RoomType.LAB,
            location="Tòa C, tầng 4",
            capacity=36,
            equipment="PC cấu hình cao, Máy chiếu",
            is_active=True,
        )

    def test_role_home_redirects_by_role(self):
        self.client.force_login(self.admin)
        res_admin = self.client.get(reverse("role_home"))
        self.assertRedirects(res_admin, reverse("nexus_view"), fetch_redirect_response=False)

        self.client.force_login(self.teacher)
        res_teacher = self.client.get(reverse("role_home"))
        self.assertRedirects(res_teacher, reverse("dashboard"), fetch_redirect_response=False)

        self.client.force_login(self.student)
        res_student = self.client.get(reverse("role_home"))
        self.assertRedirects(res_student, reverse("dashboard"), fetch_redirect_response=False)

    def test_ui_mode_switcher_present_on_both_views(self):
        self.client.force_login(self.teacher)
        dash_res = self.client.get(reverse("dashboard"))
        self.assertEqual(dash_res.status_code, 200)
        self.assertContains(dash_res, "Mô phỏng 3D")
        self.assertContains(dash_res, "Cổng Đặt phòng")

        nexus_res = self.client.get(reverse("nexus_view"))
        self.assertEqual(nexus_res.status_code, 200)
        self.assertContains(nexus_res, "Mô phỏng 3D")
        self.assertContains(nexus_res, "Cổng Đặt phòng")

    def test_admin_room_crud_and_conflict_resolution(self):
        self.client.force_login(self.admin)

        # Create room
        res = self.client.post(
            reverse("api_nexus_admin_room_create"),
            data=json.dumps({
                "name": "Lab IoT D401",
                "room_type": "lab",
                "location": "Tòa D, tầng 4",
                "capacity": 40,
                "equipment": "PC cấu hình cao, Kit IoT",
                "is_active": True,
            }),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["success"])
        self.assertTrue(Room.objects.filter(name="Lab IoT D401").exists())

        # Create two overlapping pending bookings
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=2)
        b_teacher = Booking.objects.create(
            room=self.lab1, user=self.teacher, purpose="Thực hành AI",
            start_time=start, end_time=end, attendees=25, status=Booking.Status.PENDING
        )
        b_student = Booking.objects.create(
            room=self.lab1, user=self.student, purpose="Tự học nhóm",
            start_time=start, end_time=end, attendees=10, status=Booking.Status.PENDING
        )

        # Verify conflict flag in api_nexus_data
        data_res = self.client.get(reverse("api_nexus_data")).json()
        by_id = {b["id"]: b for b in data_res["bookings"]}
        self.assertTrue(by_id[b_teacher.id]["has_conflict"])
        self.assertIn(b_student.id, by_id[b_teacher.id]["conflict_ids"])

        # Reassign student booking to lab2 and auto-approve
        reassign_res = self.client.post(
            reverse("api_nexus_admin_booking_reassign"),
            data=json.dumps({"booking_id": b_student.id, "target_room_id": self.lab2.id, "auto_approve": True}),
            content_type="application/json",
        )
        self.assertEqual(reassign_res.status_code, 200)
        b_student.refresh_from_db()
        self.assertEqual(b_student.room_id, self.lab2.id)
        self.assertEqual(b_student.status, Booking.Status.APPROVED)

        # Create another conflicting pending booking and resolve conflict for teacher
        b_conflict = Booking.objects.create(
            room=self.lab1, user=self.student, purpose="Ôn tập",
            start_time=start, end_time=end, attendees=5, status=Booking.Status.PENDING
        )
        resolve_res = self.client.post(
            reverse("api_nexus_admin_booking_resolve_conflict"),
            data=json.dumps({"booking_id": b_teacher.id}),
            content_type="application/json",
        )
        self.assertEqual(resolve_res.status_code, 200)
        b_teacher.refresh_from_db()
        b_conflict.refresh_from_db()
        self.assertEqual(b_teacher.status, Booking.Status.APPROVED)
        self.assertEqual(b_conflict.status, Booking.Status.REJECTED)

    def test_admin_user_lock_and_reset_password(self):
        self.client.force_login(self.admin)
        res = self.client.post(
            reverse("api_nexus_admin_user_toggle_active"),
            data=json.dumps({"user_id": self.student.id}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)

        pw_res = self.client.post(
            reverse("api_nexus_admin_user_reset_password"),
            data=json.dumps({"user_id": self.student.id, "new_password": "newpass123"}),
            content_type="application/json",
        )
        self.assertEqual(pw_res.status_code, 200)
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password("newpass123"))

    def test_admin_cannot_self_book_and_redirects_to_nexus(self):
        self.client.force_login(self.admin)
        res_dash = self.client.get(reverse("dashboard"))
        self.assertRedirects(res_dash, reverse("nexus_view"), fetch_redirect_response=False)

        res_book = self.client.get(reverse("booking_create"))
        self.assertRedirects(res_book, reverse("nexus_view"), fetch_redirect_response=False)

        res_api_book = self.client.post(
            reverse("api_nexus_book"),
            data=json.dumps({"room": "B201", "from": 8, "to": 10}),
            content_type="application/json",
        )
        self.assertEqual(res_api_book.status_code, 403)

    def test_task5_ai_recommend_draft_and_weekly_summary(self):
        start = timezone.now() + timedelta(hours=4)
        end = start + timedelta(hours=2)
        Booking.objects.create(
            room=self.lab1, user=self.teacher, purpose="Lớp thực hành",
            start_time=start, end_time=end, attendees=25, status=Booking.Status.APPROVED
        )

        # 1. AI Recommend rooms for Teacher (lab1 is booked at [start, end), so lab2 should rank available!)
        self.client.force_login(self.teacher)
        rec_res = self.client.post(
            reverse("api_ai_recommend_rooms"),
            data=json.dumps({
                "query": "Lớp 30 sinh viên cần Lab máy tính và máy chiếu",
                "start_time": timezone.localtime(start).strftime("%Y-%m-%dT%H:%M"),
                "end_time": timezone.localtime(end).strftime("%Y-%m-%dT%H:%M"),
            }),
            content_type="application/json",
        )
        self.assertEqual(rec_res.status_code, 200)
        recs = rec_res.json()["recommendations"]
        self.assertTrue(len(recs) >= 2)
        self.assertEqual(recs[0]["id"], self.lab2.id)
        self.assertTrue(recs[0]["is_available"])

        # 2. AI Draft approval/rejection feedback
        pending_conflict = Booking.objects.create(
            room=self.lab1, user=self.student, purpose="Ôn thi",
            start_time=start, end_time=end, attendees=15, status=Booking.Status.PENDING
        )
        pending_ok = Booking.objects.create(
            room=self.lab2, user=self.teacher, purpose="Seminar đồ họa",
            start_time=start, end_time=end, attendees=20, status=Booking.Status.PENDING
        )

        self.client.force_login(self.admin)
        draft_rej = self.client.get(reverse("api_ai_draft_feedback", args=[pending_conflict.id])).json()
        self.assertEqual(draft_rej["recommended_action"], "reject")
        self.assertIn("Trùng lịch", draft_rej["reject_draft"])

        draft_ok = self.client.get(reverse("api_ai_draft_feedback", args=[pending_ok.id])).json()
        self.assertEqual(draft_ok["recommended_action"], "approve")
        self.assertIn("Đã duyệt", draft_ok["approve_draft"])

        # 3. AI Weekly Summary
        ws_res = self.client.get(reverse("api_ai_weekly_summary")).json()
        self.assertTrue(ws_res["success"])
        self.assertGreaterEqual(ws_res["summary"]["total"], 3)
        self.assertTrue(len(ws_res["summary"]["highlights"]) >= 1)

        # 4. AI query "60" overrides form default attendees=1 and filters out 30-seat labs
        res_60 = self.client.post(
            reverse("api_ai_recommend_rooms"),
            data=json.dumps({"query": "60", "attendees": 1}),
            content_type="application/json",
        )
        self.assertEqual(res_60.status_code, 200)
        d60 = res_60.json()
        self.assertEqual(d60["parsed"]["attendees"], 60)
        self.assertFalse(d60["recommendations"][0]["fits_capacity"])
        self.assertLessEqual(d60["recommendations"][0]["score"], 39)

        Room.objects.create(
            name="Phòng học thông minh A201",
            room_type=Room.RoomType.CLASSROOM,
            location="Tòa A, tầng 2",
            capacity=60,
            equipment="Bảng tương tác thông minh, Máy chiếu 4K, Điều hoà",
            is_active=True,
        )
        res_60_ok = self.client.post(
            reverse("api_ai_recommend_rooms"),
            data=json.dumps({"query": "60", "attendees": 1}),
            content_type="application/json",
        ).json()
        self.assertEqual(res_60_ok["recommendations"][0]["name"], "Phòng học thông minh A201")
        self.assertTrue(res_60_ok["recommendations"][0]["fits_capacity"])

        # 5. Specialty keyword matching (IoT / Cisco)
        iot_lab = Room.objects.create(
            name="Lab IoT & Nhúng B204",
            room_type=Room.RoomType.LAB,
            location="Tòa B, tầng 2",
            capacity=28,
            equipment="28 PC cấu hình cao, Bộ kit Arduino & ESP32",
            is_active=True,
        )
        res_iot = self.client.post(
            reverse("api_ai_recommend_rooms"),
            data=json.dumps({"query": "20 sinh viên cần Lab IoT Arduino"}),
            content_type="application/json",
        ).json()
        self.assertEqual(res_iot["recommendations"][0]["id"], iot_lab.id)

    def test_non_admin_cannot_call_admin_apis(self):
        self.client.force_login(self.student)
        res = self.client.post(
            reverse("api_nexus_admin_room_create"),
            data=json.dumps({"name": "Hack Room"}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 403)
