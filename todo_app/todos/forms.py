from django import forms
from .models import Todo, Team
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import authenticate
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

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(required=False)
    password = forms.PasswordInput()
    error_messages = {
        "invalid_login": "Ah, ah, ah. You didn't say the magic word!",
        "inactive": "Permission denied",
    }
    def clean_username(self):
        super(CustomAuthenticationForm, self).clean()
        username = self.cleaned_data.get('email')
        if username:
            self.user_cache = authenticate(
                self.request,
                username=username,
                password= self.cleaned_data.get('password')
            )
            if self.user_cache is None:
                raise forms.ValidationError(
                    'Invalid email or password'
                )

        return super().clean()
    
    def clean_password(self):
        super(CustomAuthenticationForm, self).clean()
        password = self.cleaned_data.get('password')
        if password is None:
            raise forms.ValidationError(
                    'Invalid email or password'
                )
        return super().clean()
    