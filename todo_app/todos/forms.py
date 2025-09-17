from django import forms
from .models import Todo, Team
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import User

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

class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder':'name', 'required':True, 'style':'width: 50vh;'}),
            'description': forms.Textarea(attrs={'placeholder':'description', 'rows':3, 'required': True}),
        }
    
class PasswordRecoveryForm(forms.Form):
    email = forms.EmailField(
                widget=forms.EmailInput(attrs={'autofocus': True})
            )

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')

    def save(self, commit=True):
        user = super(CustomUserCreationForm, self).save(commit=False)
        user.username = self.cleaned_data['email'] 
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if get_user_model().objects.filter(email=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
                required=True, 
                widget=forms.EmailInput(attrs={'autofocus': True})
            )
    