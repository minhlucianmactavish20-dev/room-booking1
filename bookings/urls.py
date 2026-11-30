from django.urls import path

from . import calendar_views, checkin_views, report_views, views

urlpatterns = [
    path("", views.nexus_view, name="nexus_home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("rooms/", views.room_list, name="room_list"),
    path("rooms/<int:pk>/calendar/", calendar_views.room_calendar, name="room_calendar"),
    path("book/", views.booking_create, name="booking_create"),
    path("bookings/<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("bookings/<int:pk>/qr/", checkin_views.booking_qr, name="booking_qr"),
    path("checkin/<uuid:token>/", checkin_views.checkin, name="checkin"),
    path("waitlist/join/", views.waitlist_join, name="waitlist_join"),
    path("waitlist/<int:pk>/leave/", views.waitlist_leave, name="waitlist_leave"),
    path("approvals/", views.approval_list, name="approval_list"),
    path("approvals/<int:pk>/approve/", views.booking_approve, name="booking_approve"),
    path("approvals/<int:pk>/reject/", views.booking_reject, name="booking_reject"),
    path("report/", report_views.report, name="report"),
    path("nexus/", views.nexus_view, name="nexus_view"),
    path("api/nexus/data/", views.api_nexus_data, name="api_nexus_data"),
    path("api/nexus/book/", views.api_nexus_book, name="api_nexus_book"),
    path("api/nexus/login/", views.api_nexus_login, name="api_nexus_login"),
    path("api/nexus/register/", views.api_nexus_register, name="api_nexus_register"),
    path("api/nexus/logout/", views.api_nexus_logout, name="api_nexus_logout"),
    path("api/nexus/approve/", views.api_nexus_approve, name="api_nexus_approve"),
    path("api/nexus/reject/", views.api_nexus_reject, name="api_nexus_reject"),
    path("api/nexus/cancel/", views.api_nexus_cancel, name="api_nexus_cancel"),
    path("api/nexus/admin/room/update/", views.api_nexus_admin_room_update, name="api_nexus_admin_room_update"),
    path("api/nexus/admin/user/create/", views.api_nexus_admin_user_create, name="api_nexus_admin_user_create"),
    path("api/nexus/admin/user/toggle-role/", views.api_nexus_admin_user_toggle_role, name="api_nexus_admin_user_toggle_role"),
    path("api/nexus/admin/user/delete/", views.api_nexus_admin_user_delete, name="api_nexus_admin_user_delete"),
    path("api/nexus/change-password/", views.api_nexus_change_password, name="api_nexus_change_password"),
]