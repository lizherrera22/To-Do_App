from django import forms
from .models import Todo, Team

class DateInput(forms.DateInput):
    input_type = 'date'

class TodoForm(forms.ModelForm):
    team = forms.CharField(label="Team", required = True)
    class Meta:
        model = Todo
        fields = ['title', 'description', 'due_date', 'category', 'team']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder':'title', 'class':'form-control', 'required':True}),
            'description': forms.Textarea(attrs={'placeholder':'description', 'class':'form-control', 'rows':3}),
            'due_date': DateInput(attrs={'class':'form-control', 'required':True}),
            'category': forms.TextInput(attrs={'placeholder':'category', 'class':'form-control'}),
        }
    def clean_team(self):
        team_name = self.cleaned_data['team']
        team, created = Team.objects.get_or_create(name=team_name)
        return team
