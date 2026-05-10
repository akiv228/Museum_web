from django.shortcuts import render
from .models import Excursion
from core.api_utils import get_exchange_rates 

def excursion_list(request):
    excursions = Excursion.objects.select_related('guide', 'exhibition').all()
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    
    if request.user.is_authenticated:
        rates = get_exchange_rates()
        for exc in excursions:
            exc.usd_price = round(exc.price / rates['USD'], 2)
            exc.eur_price = round(exc.price / rates['EUR'], 2)
    
    return render(request, "tours/excursions.html", {
        "excursions": excursions,
        "is_visitor": is_visitor 
    })