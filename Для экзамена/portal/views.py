from .models import Room, Booking, Review
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, BookingForm, ReviewForm


def home(request):
    return render(request, "portal/home.html", {'today': '2026-10-16'})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.full_name}!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'portal/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'portal/login.html'
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, 'Неверный логин или пароль.')
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('home')


def room_list(request, room_type=None):
    rooms = Room.objects.filter(is_active=True)

    if room_type:
        valid_types = dict(Room.TYPE_CHOICES)
        if room_type not in valid_types:
            from django.http import Http404
            raise Http404('Неизвестный тип помещения')
        rooms = rooms.filter(room_type=room_type)

    context = {
        'rooms': rooms,
        'current_type': room_type,
        'type_title': dict(Room.TYPE_CHOICES).get(room_type, 'Все помещения'),
    }
    return render(request, 'portal/room_list.html', context)


@login_required
def cabinet(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'portal/cabinet.html', {'bookings': bookings})


@login_required
@login_required
@login_required
@login_required
def booking_create(request):
    """Создание новой заявки."""
    if request.method == 'POST':
        form = BookingForm(request.POST)

        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.status = 'new'
            booking.save()

            messages.success(
                request,
                "Заявка отправлена на рассмотрение администратору."
            )
            return redirect('cabinet')
    else:
        form = BookingForm()

    return render(
        request,
        'portal/booking_form.html',
        {'form': form}
    )

@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)

    if booking.status != 'new':
        messages.error(request, 'Отменить можно только заявку в статусе «Новая».')
        return redirect('cabinet')

    booking.status = 'cancelled'
    booking.save()
    messages.success(request, 'Заявка отменена.')
    return redirect('cabinet')


@login_required
def review_create(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)

    if booking.status != 'completed':
        messages.error(request, 'Отзыв можно оставить только после завершения мероприятия.')
        return redirect('cabinet')

    if hasattr(booking, 'review'):
        messages.error(request, 'Отзыв на эту заявку уже оставлен.')
        return redirect('cabinet')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.save()
            messages.success(request, 'Спасибо за отзыв!')
            return redirect('cabinet')
    else:
        form = ReviewForm()

    return render(
        request,
        'portal/review_form.html',
        {'form': form, 'booking': booking}
    )