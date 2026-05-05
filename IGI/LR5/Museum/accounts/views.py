from django.shortcuts import render
from .models import Contact

def contacts_list(request):
    contacts = Contact.objects.select_related('employee', 'employee__position').all()
    return render(request, "accounts/contacts.html", {"contacts": contacts})