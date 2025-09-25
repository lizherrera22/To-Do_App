from django.urls import path, include
from . import views

urlpatterns = [
    path('ping/', views.ping, name='ping'),
    path('todos/', views.todos_list, name='todos_list'),
   #path('dashboard/', views.dashboard_todos, name='dashboard'),
    path('todos/new/', views.create_todo, name='todo_create'),
    path('todos/<int:pk>/edit/', views.edit_todo, name='todo_edit'),
    path('teams/new', views.create_team, name="create_team"),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('teams/', views.teams, name='teams'),
    path('register/', views.register_view, name="register"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('password_recovery/', views.password_recovery, name = 'password_recovery'),
    path('about/', views.about, name="about"),
    path('', views.landing, name="landing"),
    path('teams/<int:id>/', views.team_detail, name='team_detail'),
    path('teams/<int:id>/add_member/', views.add_member, name='add_member'),
    path('teams/<int:id>/update_team/', views.update_team, name='update_team'),
    path('teams/cancel/', views.cancel_update, name='cancel_update'),
    path('teams/<int:id>/delete/', views.delete_team, name='team_delete'),
    path('todos/<int:pk>/delete/', views.todo_delete, name='todo_delete')

]