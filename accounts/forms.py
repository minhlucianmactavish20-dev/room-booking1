from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()
from accounts.models import Profile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Họ và tên", max_length=150, required=True)
    email = forms.EmailField(label="Email", required=True)
    role = forms.ChoiceField(
        label="Vai trò",
        choices=[
            (Profile.Role.STUDENT, "Sinh viên"),
            (Profile.Role.TEACHER, "Giáo viên"),
        ],
        initial=Profile.Role.STUDENT,
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "role", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email này đã được sử dụng bởi một tài khoản khác.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        role = self.cleaned_data.get("role", Profile.Role.STUDENT)
        if commit:
            if hasattr(user, "profile"):
                user.profile.role = role
                user.profile.save()
            else:
                Profile.objects.create(user=user, role=role)
        return user