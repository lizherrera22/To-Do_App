from django import forms
from .models import Todo, Team, TeamMember
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from itertools import chain

class DateInput(forms.DateInput):
    input_type = 'date'


class TodoForm(forms.ModelForm):
    team = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="(No team)",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Todo
        fields = ['title', 'description', 'due_date', 'team']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'title', 'class': 'form-control', 'required': True}),
            'description': forms.Textarea(attrs={'placeholder': 'description', 'class': 'form-control', 'rows': 3}),
            'due_date': DateInput(attrs={'class': 'form-control', 'required': True}),
            'category': forms.TextInput(attrs={'placeholder': 'category', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user:
            owned_teams = Team.objects.filter(owner=self.user)
            my_teams = Team.objects.filter(members__email=self.user)
            self.fields['team'].queryset = owned_teams | my_teams

        if self.instance and self.instance.pk and getattr(self.instance, 'team', None):
            self.fields['team'].initial = self.instance.team


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control','placeholder':'name', 'required':True}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder':'description', 'rows':3, 'required': True}),
        }


class PasswordRecoveryForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'autofocus': True})
    )



    def clean_email(self):
        email = self.cleaned_data["email"].strip()
       
        if not get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("No account found with that email address.")
        return email
           
    
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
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
        widget=forms.EmailInput(attrs={'class':'form-control', 'autofocus': True})
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class AddMemberForm(forms.Form):
    member_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    team = None

    def clean_member_name(self):
        name = (self.cleaned_data.get('member_name') or '').strip()
        user = get_user_model().objects
        if not name:
            raise forms.ValidationError('Please enter team member name.')
        if not user.filter(email=name).exists():
            raise forms.ValidationError('User doesn\'t exist')
        if self.team and self.team.members.filter(email=user.get(email=name)).exists():
            raise forms.ValidationError('That team member already exists.')
        return name
    
    # --- ONLY ADDITION: surface the "team not set" as a form error for the popup ---
    def clean(self):
        cleaned = super().clean()
        if not self.team:
            raise forms.ValidationError('You must set team before calling save.')
        return cleaned
    # --- END ONLY ADDITION ---

    def save(self, commit=True):
        name = (self.cleaned_data.get('member_name') or '').strip()
        user = get_user_model().objects.get(email = name)
        if not self.team:
            raise ValueError("You must set team before calling save.")
        member = TeamMember(team=self.team, email=user)
        if commit:
            member.save()
        return member


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "you@example.com",
            "autofocus": True
        })
    )

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        UserModel = get_user_model()
        if not UserModel.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("We couldn't find an account with that email.")
        return email
