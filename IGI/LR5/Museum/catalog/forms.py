from django import forms
from .models import Exhibit

class ExhibitForm(forms.ModelForm):
    class Meta:
        model = Exhibit
        fields = [
            'name', 'art_type', 'hall', 'curator', 
            'author', 'description', 'photo', 
            'received_at', 'created_year'
        ]
        widgets = {
            'received_at': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and not user.is_superuser:
            self.fields['curator'].disabled = True