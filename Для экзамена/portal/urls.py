from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),

    path('room/',views.room_list, name='room_list'),
    path('rooms/<str:room_type>/', views.room_list, name='room_list_by_type'),

    path('cabinet/', views.cabinet, name='cabinet'),
    path('booking/new/', views.booking_create, name='booking_create'),
    path('booking/<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'),
    path('booking/<int:pk>/review/', views.review_create, name='review_create'),
]