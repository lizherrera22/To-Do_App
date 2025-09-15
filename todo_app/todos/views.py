from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import Todo
from .forms import TodoForm
from django.template import loader
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate, login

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

def about(request):
    return render(request,'todos/about.html')

def dashboard(request):
    return render(request,'todos/dashboard.html')

def teams(request):
    return render(request,'todos/teams.html')

def home(request):
    template = loader.get_template('todos/navbar/navbar2.html')
    return HttpResponse(template.render())

def register_view(request):
    form = UserCreationForm()
    return render(request, "")

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():

            return redirect("/")
    else:
        form = AuthenticationForm()
    return render(request, "todos/user/login.html", {"form": form})