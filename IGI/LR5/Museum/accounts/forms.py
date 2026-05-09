from django import forms
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Visitor

class VisitorRegistrationForm(forms.ModelForm):
    username = forms.CharField(
        label="Логин", 
        max_length=150,
        widget=forms.TextInput(attrs={
            'required': True, 
            'pattern': '^[a-zA-Z0-9_.-]+$',
            'title': 'Логин может содержать только латинские буквы, цифры, точки, тире и подчеркивания.'
        })
    )
    password = forms.CharField(
        label="Пароль", 
        widget=forms.PasswordInput(attrs={
            'required': True, 
            'minlength': '8',
            'title': 'Пароль должен содержать минимум 8 символов.'
        })
    )
    
    class Meta:
        model = Visitor
        fields = ['last_name', 'first_name', 'birth_date', 'phone']
        widgets = {
            'last_name': forms.TextInput(attrs={'required': True}),
            'first_name': forms.TextInput(attrs={'required': True}),
            'phone': forms.TextInput(attrs={
                'required': True,
                'pattern': r'^\+375 \((25|29|33|44)\) \d{3}-\d{2}-\d{2}$',
                'placeholder': '+375 (29) XXX-XX-XX',
                'title': 'Формат: +375 (29) XXX-XX-XX'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        max_date = (timezone.localdate() - timedelta(days=18*365.24)).isoformat()
        self.fields['birth_date'].widget = forms.DateInput(attrs={
            'type': 'date', 
            'required': True,
            'max': max_date,
            'title': 'Вам должно быть не менее 18 лет.'
        })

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