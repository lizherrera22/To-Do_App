from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Todo, Team, TeamMember, Category


class DateInput(forms.DateInput):
    input_type = "date"


class TodoForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Select Category",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    new_category = forms.CharField(
        required=False,
        label="Or type a new category",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "e.g., Work, School, Urgent…",
        }),
    )

    class Meta:
        model = Todo
        fields = ["title", "description", "due_date", "category","team"]
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "title", "class": "form-control", "required": True}
            ),
            "description": forms.Textarea(
                attrs={"placeholder": "description", "class": "form-control", "rows": 3}
            ),
            "due_date": DateInput(attrs={"class": "form-control", "required": True}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "team": forms.Select(attrs={"class": "form-select"}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        new_category = self.cleaned_data["new_category"].strip()
        if new_category:
            category, _ = Category.objects.get_or_create(name=new_category)
            instance.category = category
        if commit:
                instance.save()
        return instance

    def __init__(self, *args, **kwargs):
        kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        self.fields["category"] = forms.ModelChoiceField(
            queryset=Category.objects.all().order_by("name"),
            required=False,
            empty_label="Select Category",
            widget=forms.Select(attrs={"class": "form-select"}),
        )

        if self.instance and self.instance.pk and getattr(self.instance, "team", None):
            self.fields["team"].initial = self.instance.team


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "name", "required": True}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "description",
                    "rows": 3,
                    "required": True,
                }
            ),
        }


class PasswordRecoveryForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "autofocus": True})
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
       
        if not get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("No account found with that email address.")
        return email
           
    
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True, widget=forms.TextInput(attrs={"class": "form-control"})
    )
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ("email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control", "autofocus": True}),
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))


class AddMemberForm(forms.Form):
    member_name = forms.CharField(
        max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"})
    )
    team = None

    def clean_member_name(self):
        name = (self.cleaned_data.get("member_name") or "").strip()
        if not name:
            raise forms.ValidationError("Please enter team member name.")
        if self.team and self.team.members.filter(full_name=name).exists():
            raise forms.ValidationError("That team member already exists.")
        return name

    def save(self, commit=True):
        if not self.team:
            raise ValueError("You must set team before calling save.")
        member = TeamMember(team=self.team, full_name=self.cleaned_data["member_name"].strip())
        if commit:
            member.save()
        return member


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
    )

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("We couldn't find an account with that email.")
        return email
