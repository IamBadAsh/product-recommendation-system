from django.shortcuts import render, redirect


def dashboard_home(request):

    if not request.user.is_authenticated:
        return redirect('auth')

    return render(request, 'dashboard.html')