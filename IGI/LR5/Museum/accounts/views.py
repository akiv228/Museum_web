from django.shortcuts import render, redirect
from django.contrib.auth import login
from .models import Contact
from .forms import VisitorRegistrationForm
from django.contrib.auth.decorators import login_required

from tickets.models import Ticket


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


@login_required
def profile_view(request):
    if hasattr(request.user, 'visitor'):
        tickets = Ticket.objects.filter(visitor=request.user.visitor).select_related('excursion', 'exhibition', 'promo_code')
        return render(request, 'accounts/profile_visitor.html', {'tickets': tickets})
    
    elif hasattr(request.user, 'employee'):
        return render(request, 'accounts/profile_employee.html') 
    
    return render(request, 'core/home.html')