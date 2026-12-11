from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator

from .models import User, Room, Booking, Review


username_validator = RegexValidator(
    regex=r'^[a-zA-Z0-9]{6,}$',
    message='Логин: только латиница и цифры, не менее 6 символов.'
)

full_name_validator = RegexValidator(
    regex=r'^[А-Яа-яЁё\s]+$',
    message='ФИО: только кириллица и пробелы.'
)

phone_validator = RegexValidator(
    regex=r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$',
    message='Телефон в формате: 8(XXX)XXX-XX-XX.'
)


class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label='Логин',
        validators=[username_validator],
        help_text='Латиница и цифры, не менее 6 символов.'
    )
    full_name = forms.CharField(
        label='ФИО',
        validators=[full_name_validator],
        help_text='Кириллица и пробелы.'
    )
    phone = forms.CharField(
        label='Телефон',
        validators=[phone_validator],
        help_text='Формат: 8(XXX)XXX-XX-XX'
    )

    class Meta:
        model = User
        fields = (
            'username', 'full_name', 'phone', 'email',
            'password1', 'password2'
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'Пользователь с таким email уже зарегистрирован.'
            )
        return email


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['room', 'date_start', 'payment_method', 'comment']
        widgets = {
            'date_start': forms.DateInput(attrs={'type': 'date'}),
            'comment': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'room': 'Помещение',
            'date_start': 'Дата начала конференции',
            'payment_method': 'Способ оплаты',
            'comment': 'Комментарий (необязательно)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-control'

        self.fields['room'].queryset = Room.objects.filter(is_active=True)
        self.fields['room'].empty_label = '- Выберите помещение -'


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'text')
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'rating': 'Оценка (от 1 до 5)',
            'text': 'Текст отзыва',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-control'