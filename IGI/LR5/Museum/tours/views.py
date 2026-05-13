import logging
from django.shortcuts import render
from .models import Excursion
from tickets.models import Ticket
from core.api_utils import get_exchange_rates

logger = logging.getLogger(__name__)


def excursion_list(request):
    logger.info(f"Пользователь {request.user if request.user.is_authenticated else 'Аноним'} запросил список экскурсий")
    
    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name')

    logger.debug(f"Параметры запроса: q={query}, sort={sort_by}")

    excursions = Excursion.objects.select_related('guide', 'exhibition').all()
    logger.debug(f"Найдено экскурсий в базе: {excursions.count()}")

    if query:
        excursions = excursions.filter(name__icontains=query) | excursions.filter(guide__last_name__icontains=query)
        logger.info(f"Поиск по запросу '{query}': найдено {excursions.count()} экскурсий")

    if sort_by in ['name', '-name', 'price', '-price']:
        excursions = excursions.order_by(sort_by)
        logger.debug(f"Сортировка экскурсий по полю: {sort_by}")

    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    is_superuser = request.user.is_superuser
    
    rates = get_exchange_rates() if request.user.is_authenticated else None
    if rates:
        logger.debug(f"Курсы валют получены: USD={rates.get('USD')}, EUR={rates.get('EUR')}")
    else:
        logger.debug("Курсы валют не запрошены (пользователь не авторизован)")

    for exc in excursions:
        if rates:
            exc.usd_price = round(exc.price / rates['USD'], 2)
            exc.eur_price = round(exc.price / rates['EUR'], 2)
            
        if is_superuser:
            exc.booked_tickets_count = Ticket.objects.filter(excursion=exc).count()
            if exc.booked_tickets_count > 0:
                logger.debug(f"Экскурсия '{exc.code}' ({exc.name}): продано {exc.booked_tickets_count} билетов")
            
    return render(request, "tours/excursions.html", {
        "excursions": excursions,
        "query": query,
        "sort_by": sort_by,
        "is_visitor": is_visitor,
        "is_superuser": is_superuser
    })