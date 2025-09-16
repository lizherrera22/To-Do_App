from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template import loader
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate, login


def home(request):
    template = loader.get_template('navbar/navbar.html')
    return HttpResponse(template.render())

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():

            return redirect("/")
    else:
        form = AuthenticationForm()
    return render(request, "user/login.html", {"form": form})

def landing(request):
    return render(request, "landing/landing.html")

def about(request):
    return render(request, "about/about.html")