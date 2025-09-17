from django.db import models

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True, blank=False)
    description = models.CharField(blank=False)
    def __str__(self): return self.name

class Todo(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=False)
    due_date = models.DateField()
    category = models.CharField(max_length=100, blank=False)
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['due_date', 'title']
    def __str__(self): return self.title
