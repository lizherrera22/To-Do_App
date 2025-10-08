from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordResetForm
from django.contrib.auth.views import PasswordResetView

from .models import Todo, Team, TeamMember, Category
from .forms import (
    TodoForm,
    CustomAuthenticationForm,
    CustomUserCreationForm,
    TeamForm,
    AddMemberForm,
    ForgotPasswordForm,   
)
from django.core.mail import send_mail
from django.conf import settings

# >>> NEW <<<
from django.db.models import Q  # used to collect teams the user owns or belongs to

def ping(request):
    return HttpResponse("pong")

@login_required
def todos_list(request):
    items = Todo.objects.all()
    return render(request, 'todos/list.html', {'todos': items})


@login_required
def dashboard_todos(request):
    items = Todo.objects.all()
    return render(request, 'todos/dashboard.html', {'todos': items})


@login_required
def create_todo(request):
    if request.method == 'POST':
        form = TodoForm(request.POST, user=request.user)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.owner = request.user

            cat_name = (request.POST.get("category_combined") or "").strip()
            if cat_name:
                normalized_name = cat_name.title()
                existing = Category.objects.filter(name__iexact=normalized_name).first()
                if existing:
                    todo.category = existing
                else:
                    todo.category = Category.objects.create(name=normalized_name)

            todo.save()
            messages.success(request,'ToDo created.')
            return redirect('dashboard')
    else:
        form = TodoForm(user=request.user)
    existing = Category.objects.values_list('name', flat=True)
    categories = sorted({(n or "").strip().title() for n in existing})
    return render(request,'todos/form.html', {'form': form, 'page_title': 'Create ToDo', 'categories': categories})

@login_required
def edit_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo, user=request.user)
        if form.is_valid():
            form.save(commit=False)

            cat_name = (request.POST.get("category_combined") or "").strip()
            if cat_name:
                normalized_name = cat_name.title()
                existing = Category.objects.filter(name__iexact=normalized_name).first()
                if existing:
                    todo.category = existing
                else:
                    todo.category = Category.objects.create(name=normalized_name)
            todo.save()

            messages.success(request, 'ToDo updated.')
            return redirect('dashboard')
    else:
        form = TodoForm(instance=todo, user=request.user)
    existing = Category.objects.values_list('name', flat=True)
    categories = sorted({(n or "").strip().title() for n in existing})

    return render(
        request,
        'todos/form.html',
        {
            'form': form,
            'page_title': 'Edit ToDo',
            'categories': categories,
        }
    )

@login_required
def dashboard(request):
    todos = Todo.objects.filter(owner=request.user)
    categories = Category.objects.all()

    # >>> NEW <<<  (compare TeamMember.email FK to User obj)
    user_teams = (
        Team.objects.filter(Q(owner=request.user) | Q(members__email=request.user))
        .distinct()
        .order_by('name')
    )

    return render(
        request,
        "todos/dashboard.html",
        {
            "todos": todos,
            "categories": categories,
            # >>> NEW <<<
            "user_teams": user_teams,
            "selected_team_name": "Teams",
        },
    )

@login_required
def dashboard_category(request, category):
    todos = Todo.objects.filter(owner=request.user)
    categories = Category.objects.all()

    if category:
        user_category = Category.objects.get(name = category)
        todos = todos.filter(category=user_category)

    # >>> NEW <<<  (compare TeamMember.email FK to User obj)
    user_teams = (
        Team.objects.filter(Q(owner=request.user) | Q(members__email=request.user))
        .distinct()
        .order_by('name')
    )

    return render(
        request,
        "todos/dashboard.html",
        {
            "todos": todos,
            "categories": categories,
            "selected": category,
            # >>> NEW <<<
            "user_teams": user_teams,
            "selected_team_name": "Teams",
        },
    )

# >>> NEW <<<  — Team-filtered dashboard views used by the new dropdown
@login_required
def dashboard_team_all(request):
    """Show all todos (no team filter) but label the Teams button as 'All Teams'."""
    todos = Todo.objects.filter(owner=request.user)
    categories = Category.objects.all()
    user_teams = (
        Team.objects.filter(Q(owner=request.user) | Q(members__email=request.user))
        .distinct()
        .order_by('name')
    )
    return render(
        request,
        "todos/dashboard.html",
        {
            "todos": todos,
            "categories": categories,
            "user_teams": user_teams,
            "selected_team_name": "All Teams",
        },
    )

@login_required
def dashboard_team(request, team_id):
    """Filter todos by a specific team the user belongs to/owns."""
    # Only allow teams the user owns or is a member of
    user_team_qs = Team.objects.filter(
        Q(owner=request.user) | Q(members__email=request.user)
    ).distinct()
    team = get_object_or_404(user_team_qs, id=team_id)

    todos = Todo.objects.filter(owner=request.user, team=team)
    categories = Category.objects.all()
    user_teams = user_team_qs.order_by('name')

    return render(
        request,
        "todos/dashboard.html",
        {
            "todos": todos,
            "categories": categories,
            "user_teams": user_teams,
            "selected_team_name": team.name,
        },
    )
# >>> END NEW <<<

@login_required
def teams(request):
    owned_teams = Team.objects.filter(owner=request.user).order_by('name')
    foreign_teams = TeamMember.objects.filter(email=request.user)
    return render(request, 'todos/teams.html', {'teams': owned_teams, 'other_teams': foreign_teams})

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
    show_modal = (request.GET.get("sent") == "1")

    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            reset_view = PasswordResetView.as_view(
                template_name="todos/user/password_recovery.html",
                email_template_name="todos/user/password_reset_email.html",
                subject_template_name="todos/user/password_reset_subject.txt",
                success_url=f"{reverse('password_recovery')}?sent=1"
            )
            return reset_view(request)
    else:
        form = ForgotPasswordForm()

    return render(
        request,
        "todos/user/password_recovery.html",
        {"form": form, "show_modal": show_modal},
    )



@login_required
def create_team(request):
    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.owner = request.user
            team.save()
            messages.success(request, 'Team created.')
            return redirect('teams')
    else:
        form = TeamForm()
    return render(request, 'todos/teams/create_team.html', {'form': form})


def landing(request):
    return render(request, "todos/landing/landing.html")


def about(request):
    return render(request, "todos/about/about.html")


@login_required
def team_detail(request, id):
    team = get_object_or_404(Team.objects.prefetch_related('members'), pk=id, owner=request.user)
    form = TeamForm(instance=team)
    add_form = AddMemberForm()
    members = team.members.all()
    return render(request, 'todos/team_detail.html', {
        'team': team, 'form': form, 'add_form': add_form, 'members': members
    })


@login_required
def add_member(request, id):
    team = get_object_or_404(Team, pk=id)
    if request.method == "POST":
        form = AddMemberForm(request.POST)
        form.team = team
        if form.is_valid():
            form.save()
            messages.success(request, 'Member added.')
        else:
            for _, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
        return redirect('team_detail', id=team.id)
    return redirect('team_detail', id=team.id)


@login_required
def update_team(request, id):
    team = get_object_or_404(Team, pk=id)
    if request.method == 'POST':
        form = TeamForm(request.POST, instance=team)
        add_form = AddMemberForm()
        if form.is_valid():
            form.save()
            return redirect('teams')
        else:
            members = team.members.all()
            messages.error(request, 'Please fix the errors shown.')
            return render(request, 'todos/team_detail.html', {
                'team': team, 'form': form, 'add_form': add_form, 'members': members,
            })
    return redirect('team_detail', id=team.id)


@require_POST
def delete_team(request, id):
    team = get_object_or_404(Team, pk=id)
    team.delete()
    messages.success(request, 'Team deleted.')
    return redirect('teams')

@require_POST
def todo_delete(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.delete()
    messages.success(request, 'ToDo deleted.')
    return redirect('dashboard')


@login_required
def cancel_update(request):
    return redirect('landing')
