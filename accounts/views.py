from django.shortcuts import render, HttpResponse, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required

# Create your views here.

@login_required
def home(request):
    return render(request,"home.html")

# def Rigister(request):
#     if request.method.lower() == 'post':
#         username = request.POST.get('username')
#         password1 = request.POST.get('password1')
#         password2 = request.POST.get('password2')
#         if password1 == password2:
#             user = User.objects.create_user(username=username, password=password1)
#             return HttpResponse("Rigisterd")
#         return render(request, 'rigister.html', {'info':"Invalid username and passwaord"})
#     else:
#         return render(request, 'rigister.html')
    
def login_view(request):
    if request.method.lower() == 'post':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {'info':"Invalid username and password"})
    else:
        return render(request, 'login.html')
    
def logout_view(request):
    return redirect('Rigister')
