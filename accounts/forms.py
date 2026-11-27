from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    role = forms.ChoiceField(choices=UserProfile.ROLE_CHOICES)
    institution_name = forms.CharField(required=False, max_length=200)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "institution_name", "password1", "password2"]

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("role") == "institution" and not cleaned.get("institution_name"):
            self.add_error("institution_name", "Institution name is required.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.email = self.cleaned_data["email"]
            user.first_name = self.cleaned_data.get("first_name", "")
            user.last_name = self.cleaned_data.get("last_name", "")
            user.save()
            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data["role"],
                institution_name=self.cleaned_data.get("institution_name", ""),
                is_approved=False,
            )
        return user

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Username"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))
