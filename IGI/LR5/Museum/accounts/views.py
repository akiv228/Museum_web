from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Contact
from .forms import VisitorRegistrationForm
from tickets.models import Ticket

def contacts_list(request):
    contacts = Contact.objects.select_related('employee', 'employee__position').all()
    return render(request, "accounts/contacts.html", {"contacts": contacts})

def register_visitor(request):
    if request.method == 'POST':
        form = VisitorRegistrationForm(request.POST)
        if form.is_valid():
            visitor = form.save()
            login(request, visitor.user) 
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
        employee = request.user.employee
        curated_exhibits = employee.curated_exhibits.select_related('hall', 'art_type').all()

        today = timezone.localdate()
        upcoming_tours = Ticket.objects.filter(
            excursion__guide=employee,
            visit_date__gte=today
        ).select_related('excursion', 'visitor').order_by('visit_date')

        context = {
            'employee': employee,
            'curated_exhibits': curated_exhibits,
            'upcoming_tours': upcoming_tours,
        }
        return render(request, 'accounts/profile_employee.html', context)
    
    return render(request, 'core/home.html')