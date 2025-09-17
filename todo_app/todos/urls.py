from django.urls import path, include
from . import views

urlpatterns = [
    path('ping/', views.ping, name='ping'),
    path('todos/', views.todos_list, name='todos_list'),
    path('todos/new/', views.create_todo, name='todo_create'),
    path('todos/<int:pk>/edit/', views.edit_todo, name='todo_edit'),
    path("about/", views.about, name="about"),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('teams/', views.teams, name='teams'),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('register/', views.register_view, name="register"),
    path('password_recovery/', views.password_recovery, name = 'password_recovery'),
    path('', views.landing, name="landing")
]