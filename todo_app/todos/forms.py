from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from itertools import chain
import json

from .models import Todo, Team, TeamMember, Category


class DateInput(forms.DateInput):
    input_type = "date"


class TodoForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    new_category = forms.CharField(
        required=False,
        label="Or type a new category",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "e.g., Work, School, Urgent…",
            }
        ),
    )

    team = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="(No team)",
        widget=forms.Select(attrs={"class": "form-control", "id": "id_team"}),
    )

    assignee = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        label="Assign to",
        widget=forms.Select(attrs={"class": "form-control", "id": "id_assignee"}),
    )

    class Meta:
        model = Todo
        fields = ["title", "description", "due_date", "team", "assignee", "category"]
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "title", "class": "form-control", "required": True}
            ),
            "description": forms.Textarea(
                attrs={"placeholder": "description", "class": "form-control", "rows": 3}
            ),
            "due_date": DateInput(attrs={"class": "form-control", "required": True}),
            "category": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user:
            self.fields["assignee"].widget.attrs["data-me"] = str(self.user.id)

        if self.user:
            owned_teams = Team.objects.filter(owner=self.user)
            my_teams = Team.objects.filter(members__email=self.user)
            teams_qs = (owned_teams | my_teams).distinct()
        else:
            teams_qs = Team.objects.none()

        # make sure dropdown shows those teams
        self.fields["team"].queryset = teams_qs

        # map that will hold id and email of members and all teams
        members_by_team = {}

        for t in teams_qs:
            # pull member ids from selected team
            member_ids = list(
                TeamMember.objects.filter(team=t, email_id__isnull=False)
                .values_list("email_id", flat=True)
            )

            # allow assigning yourself
            if self.user and self.user.id not in member_ids:
                member_ids.append(self.user.id)

            users = list(
                User.objects.filter(id__in=member_ids)
                .order_by("email")
                .values("id", "email")
            )
            members_by_team[str(t.id)] = users

        # if no team then only logged in user should appear
        members_by_team[""] = (
            [{"id": self.user.id, "email": getattr(self.user, "email", "Me")}]
            if self.user
            else []
        )

        self.fields["team"].widget.attrs["data-members"] = json.dumps(members_by_team)
        team_id = (
            self.data.get("team")
            or self.initial.get("team")
            or getattr(self.instance, "team_id", None)
        )

        # if there is selected team, keep assigned to dropdown available
        if team_id:
            current = members_by_team.get(str(team_id), [])
            allowed_ids = [u["id"] for u in current]
            self.fields["assignee"].queryset = User.objects.filter(id__in=allowed_ids)
            self.fields["assignee"].disabled = False

        # no team chosen, keep assigned to disabled and set to logged in user
        else:
            if self.user:
                self.fields["assignee"].queryset = User.objects.filter(id=self.user.id)
                self.fields["assignee"].initial = self.user
            else:
                self.fields["assignee"].queryset = User.objects.none()
            self.fields["assignee"].disabled = True

    def clean(self):
        # checks:
        # if team is selected assignee must be member of that team or logged in user
        # if no team selected, assignee forced to be logged in user
        cleaned = super().clean()
        team = cleaned.get("team")
        assignee = cleaned.get("assignee")

        if team:
            allowed_ids = list(
                TeamMember.objects.filter(team=team, email_id__isnull=False)
                .values_list("email_id", flat=True)
            )

            if self.user:
                allowed_ids.append(self.user.id)

            # if user tries to pick someone not on team
            if assignee and assignee.id not in allowed_ids:
                raise forms.ValidationError(
                    "Assignee must be a member of the selected team (or yourself)."
                )
        else:
            if self.user:
                cleaned["assignee"] = self.user

        return cleaned

    def save(self, commit=True):
        todo = super().save(commit=False)
        new_category = self.cleaned_data["new_category"].strip()
        todo.owner = self.cleaned_data.get("assignee") or self.user
        if new_category:
            category, _ = Category.objects.get_or_create(name=new_category)
            todo.category = category
        if commit:
            todo.save()
        return todo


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
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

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
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )


# Replace the entire AddMemberForm with this

class AddMemberForm(forms.Form):
    # keep the same field name so your template doesn't need changes
    member_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
        label="Team member email"
    )

    # set by the view before calling is_valid()
    team = None

    def clean_member_name(self):
        name = (self.cleaned_data.get("member_name") or "").strip()
        User = get_user_model()

        if not name:
            raise forms.ValidationError("Please enter team member email.")

        # find the user by email
        try:
            user = User.objects.get(email__iexact=name)
        except User.DoesNotExist:
            raise forms.ValidationError("User doesn't exist.")

        # prevent duplicates on this team
        if self.team and self.team.members.filter(email=user).exists():
            raise forms.ValidationError("That team member already exists.")

        # stash for save()
        self._member_user = user
        return name

    def save(self, commit=True):
        if not self.team:
            raise ValueError("You must set team before calling save.")
        if not hasattr(self, "_member_user"):
            self.full_clean()  # ensure clean() ran

        member = TeamMember(team=self.team, email=self._member_user)
        if commit:
            member.save()
        return member


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "you@example.com"}
        ),
    )

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("We couldn't find an account with that email.")
        return email
