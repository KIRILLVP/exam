from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html

from .models import Booking, Review, Room, User


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'room_type',
        'capacity',
        'price',
        'is_active',
        'image_preview',
    )
    readonly_fields = ('image_preview',)
    list_filter = ('room_type', 'is_active')
    search_fields = ('name', 'description')

    @admin.display(description='Превью')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 60px;" />',
                obj.image.url,
            )
        return '-'


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'full_name', 'phone', 'email', 'is_staff')
    search_fields = ('username', 'full_name', 'phone', 'email')
    list_filter = ('is_staff', 'is_superuser', 'is_active')

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительно', {'fields': ('full_name', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительно', {'fields': ('full_name', 'phone')}),
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'room',
        'date_start',
        'payment_method',
        'status',
        'created_at',
    )
    list_filter = ('status', 'payment_method', 'room', 'date_start')
    search_fields = (
        'user__username',
        'user__full_name',
        'room__name',
        'comment',
    )
    date_hierarchy = 'date_start'
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('booking', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('booking__user__username', 'text')
    readonly_fields = ('created_at',)