import os
from django.shortcuts import render, redirect

def login_view(request):
    env_username = os.environ.get("USER_NAME", "").strip()
    env_password = os.environ.get("PASSWORD", "").strip()

    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = (request.POST.get("password") or "").strip()

        if username == env_username and password == env_password:
             return redirect('container_list')
        else:
            return render(request, "login/index.html", {"error": "Kullanıcı adı veya şifre yanlış!"})

    return render(request, "login/index.html")
