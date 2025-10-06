from django.db import models
from django.contrib.auth.models import User


class Team(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="teams",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return self.name


class TeamMember(models.Model):
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="members",
    )

    email = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="users",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return self.team.name
    
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    def __str__(self) -> str:
        return self.name


class Todo(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)

    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="todos")


    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="todo",
    )

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="user_todos",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return self.title
