from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group

# from .models import UserProfi
from .permissions import ROLE_CHOICES, ROLE_NAMES

User = get_user_model()


def assign_user_role(user, role_name):
    """
    Atribui role IMS ba utilizadór.
    """

    if role_name not in ROLE_NAMES:
        raise ValueError('Role nee la válidu.')

    group, _ = Group.objects.get_or_create(name=role_name)

    # Hasai de'it role IMS antigu, la apaga grupu seluk.
    user.groups.remove(
        *Group.objects.filter(name__in=ROLE_NAMES)
    )

    # Atribui role IMS foun.
    user.groups.add(group)

    # Admin de'it mak hetan asesu Django Admin.
    user.is_staff = (
        role_name == 'Admin' or user.is_superuser
    )

    user.save(update_fields=['is_staff'])


def save_user_with_role(form, user, commit):
    """
    Rai utilizadór no atribui role ho seguru.
    """

    role_name = form.cleaned_data['role']

    if commit:
        user.save()
        form.save_m2m()
        assign_user_role(user, role_name)

    else:
        original_save_m2m = form.save_m2m

        def save_m2m():
            original_save_m2m()
            assign_user_role(user, role_name)

        form.save_m2m = save_m2m

    return user


class UserCreateForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label='User Role',
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'role',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = (
                'form-select'
                if isinstance(field.widget, forms.Select)
                else 'form-control'
            )

    def save(self, commit=True):
        user = super().save(commit=False)

        return save_user_with_role(
            self,
            user,
            commit,
        )


class UserEditForm(forms.ModelForm):
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label='User Role',
        widget=forms.Select(
            attrs={'class': 'form-select'}
        ),
    )

    is_active = forms.BooleanField(
        required=False,
        label='Account active',
        widget=forms.CheckboxInput(
            attrs={'class': 'form-check-input'}
        ),
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'is_active',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        input_configs = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        for field_name, widget in input_configs.items():
            if field_name in self.fields:
                self.fields[field_name].widget = widget

        if self.instance and self.instance.pk:
            current_role = self.instance.groups.filter(
                name__in=ROLE_NAMES
            ).values_list('name', flat=True).first()

            if current_role:
                self.fields['role'].initial = current_role

    def save(self, commit=True):
        user = super().save(commit=False)

        return save_user_with_role(
            self,
            user,
            commit,
        )


class UserDetailsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'first_name',
            'last_name',
            'email',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        field_configs = {
            'first_name': (
                'Naran',
                forms.TextInput(attrs={'class': 'form-control'}),
            ),
            'last_name': (
                'Apelidu',
                forms.TextInput(attrs={'class': 'form-control'}),
            ),
            'email': (
                'Email',
                forms.EmailInput(attrs={'class': 'form-control'}),
            ),
        }
        for field_name, (label_text, widget) in field_configs.items():
            if field_name in self.fields:
                self.fields[field_name].label = label_text
                self.fields[field_name].widget = widget