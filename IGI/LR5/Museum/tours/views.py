from django.shortcuts import render
from .models import Excursion
from tickets.models import Ticket
from core.api_utils import get_exchange_rates

def excursion_list(request):
    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name')

    excursions = Excursion.objects.select_related('guide', 'exhibition').all()

    if query:
        excursions = excursions.filter(name__icontains=query) | excursions.filter(guide__last_name__icontains=query)

    if sort_by in ['name', '-name', 'price', '-price']:
        excursions = excursions.order_by(sort_by)

    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    is_superuser = request.user.is_superuser
    
    rates = get_exchange_rates() if request.user.is_authenticated else None

    for exc in excursions:
        if rates:
            exc.usd_price = round(exc.price / rates['USD'], 2)
            exc.eur_price = round(exc.price / rates['EUR'], 2)
            
        if is_superuser:
            exc.booked_tickets_count = Ticket.objects.filter(excursion=exc).count()
            
    return render(request, "tours/excursions.html", {
        "excursions": excursions,
        "query": query,
        "sort_by": sort_by,
        "is_visitor": is_visitor,
        "is_superuser": is_superuser
    })