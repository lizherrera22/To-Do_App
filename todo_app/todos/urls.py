from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.landing, name="landing"),
    path('ping/', views.ping, name='ping'),

    path('about/', views.about, name="about"),

    path('todos/', views.todos_list, name='todos_list'),
    path('todos/new/', views.create_todo, name='todo_create'),
    path('todos/<int:pk>/edit/', views.edit_todo, name='todo_edit'),
    path('todos/<int:pk>/delete/', views.todo_delete, name='todo_delete'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/<str:category>/', views.dashboard_category, name='dashboard_category'),

    # --- NEW: Teams filter routes for the dashboard ---
    path('dashboard/team/all/', views.dashboard_team_all, name='dashboard_team_all'),
    path('dashboard/team/<int:team_id>/', views.dashboard_team, name='dashboard_team'),
    # --------------------------------------------------

    path('register/', views.register_view, name="register"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('password_recovery/', views.password_recovery, name = 'password_recovery'),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="todos/user/password_reset_confirm.html"
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="todos/user/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),

    path('teams/', views.teams, name='teams'),
    path('teams/new', views.create_team, name="create_team"),
    path('teams/<int:id>/', views.team_detail, name='team_detail'),
    path('teams/<int:id>/add_member/', views.add_member, name='add_member'),
    path('teams/<int:id>/update_team/', views.update_team, name='update_team'),
    path('teams/cancel/', views.cancel_update, name='cancel_update'),
    path('teams/<int:id>/delete/', views.delete_team, name='team_delete'),
]
