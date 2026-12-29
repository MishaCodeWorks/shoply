from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.forms import ModelForm


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    password2 = forms.CharField(
        error_messages = {
            'password_mismatch': 'Паролі не збігаються'
        }
    )


    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

        error_messages = {
            'username': {'unique': 'Користувач із таким ім’ям уже існує.'},
            'email': {'unique': 'Користувач із такою поштою уже існує'},
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'Користувач із такою поштою вже існує'
            )
        return email

class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'email')

