from django.shortcuts import render
from .models import PromoCode
from tours.models import Excursion

def pricing_view(request):
    active_promos = [p for p in PromoCode.objects.all() if p.is_active]
    excursions = Excursion.objects.all()
    
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    
    context = {
        'promos': active_promos,
        'excursions': excursions,
        'is_visitor': is_visitor,  
    }
    return render(request, 'tickets/pricing.html', context)