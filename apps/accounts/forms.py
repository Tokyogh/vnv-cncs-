from django import forms
from django.contrib.auth.forms import AuthenticationForm
class VinovaLoginForm(AuthenticationForm):
    username = forms.CharField(label='Usuario o correo')
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
