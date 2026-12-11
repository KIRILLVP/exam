from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class User(AbstractUser):
    """Кастомный пользователь с ФИО и телефоном."""

    full_name = models.CharField(
        'ФИО',
        max_length=150,
        help_text='Только кириллица и пробелы',
    )
    phone = models.CharField(
        'Телефон',
        max_length=20,
        help_text='Формат: 8XXX XXX XX XX',
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username


class Room(models.Model):
    TYPE_CHOICES = [
        ('auditorium', 'Аудитория'),
        ('coworking', 'Коворкинг'),
        ('cinema', 'Кинозал'),
    ]

    name = models.CharField('Название', max_length=100, unique=True)
    room_type = models.CharField(
        'Тип помещения',
        max_length=20,
        choices=TYPE_CHOICES,
        default='auditorium',
    )
    capacity = models.PositiveIntegerField('Вместимость, чел.', default=10)
    price = models.DecimalField(
        'Стоимость, руб.',
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Доступно для брони', default=True)
    image = models.ImageField(
        'Изображение',
        upload_to='rooms/',
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = 'Помещение'
        verbose_name_plural = 'Помещения'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.get_room_type_display()})'


class Booking(models.Model):
    """Заявка на бронирование помещения."""

    PAYMENT_CHOICES = [
        ('offline', 'Очное посещение'),
        ('sbp', 'Перевод по СБП'),
    ]

    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('assigned', 'Мероприятие назначено'),
        ('completed', 'Завершено'),
        ('rejected', 'Отклонена'),
        ('cancelled', 'Отменена'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='Пользователь',
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name='bookings',
        verbose_name='Помещение',
    )
    date_start = models.DateField('Дата начала конференции')
    payment_method = models.CharField(
        'Способ оплаты',
        max_length=20,
        choices=PAYMENT_CHOICES,
        default='offline',
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
    )
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заявка №{self.pk} — {self.user.username} — {self.room.name}'


class Review(models.Model):
    """Отзыв о проведённом мероприятии."""

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name='Заявка',
    )
    text = models.TextField('Текст отзыва')
    rating = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
    )
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Отзыв на заявку №{self.booking.pk} — {self.rating}/5'