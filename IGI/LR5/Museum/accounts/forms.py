from django import forms
from django.contrib.auth.models import User
from .models import Visitor

class VisitorRegistrationForm(forms.ModelForm):
    username = forms.CharField(label="Логин", max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)
    
    class Meta:
        model = Visitor
        fields = ['last_name', 'first_name', 'birth_date', 'phone']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Пользователь с таким логином уже существует. Выберите другой.")
        return username

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password']
        )
        visitor = super().save(commit=False)
        visitor.user = user
        if commit:
            visitor.save()
        return visitor