from django import forms
from .models import Ticket

class TicketBuyForm(forms.Form):
    age_group = forms.ChoiceField(
        choices=Ticket.AgeGroup.choices, 
        label="Возрастная категория",
        required=False,
        widget=forms.Select(attrs={'style': 'padding: 8px; width: 100%;', 'id': 'id_age_group'})
    )
    
    visit_date = forms.DateTimeField(
        required=True, 
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'style': 'padding: 8px; width: 100%;', 'id': 'id_visit_date'}), 
        label="Дата и точное время посещения"
    )
    
    promo = forms.CharField(
        required=False, 
        label="Промокод (если есть)",
        widget=forms.TextInput(attrs={'placeholder': 'Введите код', 'style': 'padding: 8px; width: 100%;', 'id': 'id_promo'})
    )

    def __init__(self, *args, **kwargs):
        self.is_excursion = kwargs.pop('is_excursion', False)
        super().__init__(*args, **kwargs)
        if self.is_excursion:
            del self.fields['age_group']

    def clean(self):
        return super().clean()