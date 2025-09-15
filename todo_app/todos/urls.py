from django.urls import path, include

from . import views

urlpatterns = [
    path('login/', views.login_view, name="login"),
    path('', views.home, name="navbar"),
    path('', views.landing, name="landing")
]