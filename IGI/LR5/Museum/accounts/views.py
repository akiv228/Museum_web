from django.shortcuts import render, redirect
from django.contrib.auth import login
from .models import Contact
from .forms import VisitorRegistrationForm

def contacts_list(request):
    contacts = Contact.objects.select_related('employee', 'employee__position').all()
    return render(request, "accounts/contacts.html", {"contacts": contacts})

def register_visitor(request):
    if request.method == 'POST':
        form = VisitorRegistrationForm(request.POST)
        if form.is_valid():
            visitor = form.save()
            login(request, visitor.user) # автоматически логиним после регистрации
            return redirect('core:home')
    else:
        form = VisitorRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})
