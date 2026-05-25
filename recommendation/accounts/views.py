from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def auth_page(request):

    # If already logged in
    if request.user.is_authenticated:
        return redirect('dashboard')

    # SIGNUP
    if request.method == 'POST' and 'signup' in request.POST:

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('auth')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)

        return redirect('dashboard')

    # LOGIN
    if request.method == 'POST' and 'login' in request.POST:

        username = request.POST.get('login_username')
        password = request.POST.get('login_password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('dashboard')

        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'auth.html')


def logout_view(request):

    logout(request)

    return redirect('auth')