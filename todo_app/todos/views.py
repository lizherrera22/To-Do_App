from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import Todo
from .forms import TodoForm, CustomAuthenticationForm, CustomUserCreationForm, PasswordRecoveryForm, TeamForm
from django.template import loader
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate, login, logout

def ping(request):
    return HttpResponse("pong")

def todos_list(request):
    items = Todo.objects.all()
    return render(request,'todos/list.html', {'todos': items})

def create_todo(request):
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'ToDo created.')
            return redirect('todos_list')
    else:
        form = TodoForm()
    return render(request,'todos/form.html', {'form': form, 'page_title': 'Create ToDo'})

def edit_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            form.save()
            messages.success(request,'ToDo updated.')
            return redirect('todos_list')
    else:
        form = TodoForm(instance=todo)
    return render(request,'todos/form.html', {'form': form, 'page_title': 'Edit ToDo'})

def dashboard(request):
    return render(request,'todos/dashboard.html')

def teams(request):
    return render(request,'todos/teams.html')

def home(request):
    return render(request, 'todos/navbar/navbar2.html')

def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(data=request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
    else:
        form = CustomUserCreationForm()
    return render(request, "todos/user/register.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("/")
    else:
        form = CustomAuthenticationForm()
    return render(request, "todos/user/login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("/")

def password_recovery(request):
    if request.method == "POST":
        return redirect("/")
    form = PasswordRecoveryForm()
    return render(request, "todos/user/password_recovery.html", {"form": form})

def create_team(request):
    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'Team created.')
            return redirect('/')
    else:
        form = TeamForm()
    return render(request,'todos/teams/create_team.html', {'form': form})

def landing(request):
    return render(request, "todos/landing/landing.html")

def about(request):
    return render(request, "todos/about/about.html")
