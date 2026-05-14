import json
import logging
from decimal import Decimal
from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import PromoCode, Ticket
from tours.models import Excursion
from catalog.models import Exhibition, Exposition
from .forms import TicketBuyForm

logger = logging.getLogger(__name__)


def promos_view(request):
    logger.info(f"Пользователь {request.user if request.user.is_authenticated else 'Аноним'} запросил список промокодов")
    all_p = PromoCode.objects.all()
    active_promos = [p for p in all_p if p.is_active]
    archived_promos = [p for p in all_p if not p.is_active]
    
    logger.debug(f"Найдено активных промокодов: {len(active_promos)}, в архиве: {len(archived_promos)}")
    
    return render(request, "tickets/promos.html", {
        "active": active_promos,
        "archive": archived_promos,
    })


@login_required
def buy_ticket(request):
    if not hasattr(request.user, 'visitor'):
        messages.error(request, "Только посетители могут покупать билеты.")
        return redirect('core:home')

    target_type = request.GET.get('type')
    target_id   = request.GET.get('id')
    exhibition  = None
    excursion   = None
    exposition  = None 

    if target_type == 'exh':
        exhibition = get_object_or_404(Exhibition, id=target_id)
    elif target_type == 'exc':
        excursion = get_object_or_404(Excursion, id=target_id)
    elif target_type == 'expo':
        exposition = get_object_or_404(Exposition, id=target_id)
    else:
        return redirect('core:home')

    today = timezone.now()

    if exhibition and exhibition.end_date < today.date():
        messages.error(request, "Эта выставка уже завершилась.")
        return redirect('catalog:exhibitions')

    is_exc = excursion is not None

    if request.method == 'POST':
        form = TicketBuyForm(request.POST, is_excursion=is_exc)
        if form.is_valid():
            visit_date = form.cleaned_data['visit_date'] 
            promo_str  = form.cleaned_data['promo']
            age_group  = form.cleaned_data.get('age_group', Ticket.AgeGroup.ADULT)

            if visit_date < today:
                form.add_error('visit_date', 'Нельзя выбрать прошедшее время.')
                return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion, exposition))

            if exhibition and not (exhibition.start_date <= visit_date.date() <= exhibition.end_date):
                form.add_error('visit_date', f'Дата должна быть в период выставки: {exhibition.start_date.strftime("%d.%m.%Y")} — {exhibition.end_date.strftime("%d.%m.%Y")}.')
                return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion, exposition))

            if exhibition:
                base_price = exhibition.price_adult if age_group == Ticket.AgeGroup.ADULT else exhibition.price_child
            elif exposition:
                base_price = exposition.price_adult if age_group == Ticket.AgeGroup.ADULT else exposition.price_child
            else:
                base_price = excursion.price 

            day_type = Ticket.DayType.WEEKDAY
            if visit_date.weekday() >= 5:
                day_type = Ticket.DayType.WEEKEND
                base_price = base_price * Decimal('1.15')

            promo_obj = None
            if promo_str:
                promo_obj = PromoCode.objects.filter(
                    code=promo_str, is_archived=False,
                    valid_from__lte=today.date(), valid_to__gte=today.date(),
                ).first()
                if promo_obj:
                    discount = Decimal(promo_obj.discount_percent) / Decimal('100')
                    base_price = base_price - (base_price * discount)
                else:
                    form.add_error('promo', 'Промокод недействителен, истёк или находится в архиве.')
                    return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion, exposition))

            final_price = round(base_price, 2)
            
            Ticket.objects.create(
                visitor=request.user.visitor,
                exhibition=exhibition,
                excursion=excursion,
                exposition=exposition,
                age_group=age_group,
                visit_date=visit_date,
                day_type=day_type,
                price=final_price,
                promo_code=promo_obj,
            )

            messages.success(request, "Билет на выбранное время успешно оформлен!")
            return redirect('accounts:profile')
    else:
        form = TicketBuyForm(is_excursion=is_exc)

    return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion, exposition))


def _ctx(form, exhibition, excursion, exposition=None):
    today = timezone.localdate()
    active_promos = PromoCode.objects.filter(is_archived=False, valid_from__lte=today, valid_to__gte=today)
    promos_data = [{'code': p.code, 'discount_percent': p.discount_percent} for p in active_promos]

    return {
        'form': form,
        'exhibition': exhibition,
        'excursion': excursion,
        'exposition': exposition,
        'promos_json': json.dumps(promos_data),
    }


@login_required
def cancel_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, visitor=request.user.visitor)
    
    if request.method == 'POST':
        now = timezone.now()
        
        if ticket.visit_date:
            cancellation_deadline = ticket.visit_date - timedelta(days=1)
            
            if now < cancellation_deadline:
                ticket.delete()
                messages.success(request, "Билет успешно отменен и удален.")
            else:
                messages.error(request, "Отмена невозможна. До начала сеанса осталось менее 24 часов.")
        else:
            messages.error(request, "Ошибка: у билета не указана дата.")
            
    return redirect('accounts:profile')