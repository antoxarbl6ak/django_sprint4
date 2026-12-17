from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Post, Comment

User = get_user_model()


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = (
            "title",
            "text",
            "pub_date",
            "image",
            "location",
            "category",
            "is_published",
        )
        labels = {
            "title": "Заголовок",
            "text": "Текст поста",
            "pub_date": "Дата и время публикации",
            "image": "Изображение",
            "location": "Локация",
            "category": "Категория",
            "is_published": "Опубликован",
        }
        help_texts = {
            "pub_date": (
                "Если установить дату и время в будущем — "
                "можно делать отложенные публикации."
            )
        }
        widgets = {
            "text": forms.Textarea(attrs={"class": "form-control", "rows": 10}),
            "pub_date": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
            "location": forms.Select(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "is_published": forms.CheckboxInput(),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("text",)
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Напишите ваш комментарий...",
                }
            ),
        }
        labels = {
            "text": "Комментарий",
        }


class UserProfileForm(forms.ModelForm):
    email_confirm = forms.EmailField(
        label="Подтверждение email",
        required=False,
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]
        labels = {
            "username": "Имя пользователя",
            "first_name": "Имя",
            "last_name": "Фамилия",
            "email": "Email",
        }
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = False
        self.fields["last_name"].required = False
        if self.instance and self.instance.pk:
            self.fields["email_confirm"].initial = self.instance.email

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.exclude(pk=self.instance.pk).filter(username=username).exists():
            raise ValidationError("Пользователь с таким именем уже существует")
        return username

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        email_confirm = cleaned_data.get("email_confirm")

        if email and email_confirm and email != email_confirm:
            raise ValidationError("Email и подтверждение email не совпадают")

        if (
            email
            and User.objects.exclude(pk=self.instance.pk).filter(email=email).exists()
        ):
            raise ValidationError("Пользователь с таким email уже существует")

        return cleaned_data
