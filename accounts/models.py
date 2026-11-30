from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    class Role(models.TextChoices):
        STUDENT = "student", "Sinh viên"
        TEACHER = "teacher", "Giáo viên"
        ADMIN = "admin", "Quản trị"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField("Vai trò", max_length=10, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField("Số điện thoại", max_length=15, blank=True)

    class Meta:
        verbose_name = "Hồ sơ người dùng"
        verbose_name_plural = "Hồ sơ người dùng"

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN or self.user.is_superuser or self.user.is_staff

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_approver(self):
        # Admin và Giáo viên có quyền duyệt/xem báo cáo
        return self.role in (self.Role.TEACHER, self.Role.ADMIN) or self.user.is_superuser


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        role = Profile.Role.ADMIN if instance.is_superuser else Profile.Role.STUDENT
        Profile.objects.create(user=instance, role=role)