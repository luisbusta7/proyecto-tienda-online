from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login

from .forms import RegisterForm

def register(request):
    if request.user.is_authenticated:
        return redirect("tienda:product_list")
    
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenido, {user.username}! Tu cuenta se ha creado")
            return redirect("tienda:product_list")
    else:
        form = RegisterForm()
    return render(request, "usuarios/register.html", {"form": form})