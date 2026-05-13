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
from catalog.models import Exhibition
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
    logger.info(f"Пользователь {request.user.username} (ID: {request.user.id}) начал процесс покупки билета")
    
    if not hasattr(request.user, 'visitor'):
        logger.warning(f"Пользователь {request.user.username} попытался купить билет, но не является посетителем")
        messages.error(request, "Только посетители могут покупать билеты.")
        return redirect('core:home')

    target_type = request.GET.get('type')
    target_id = request.GET.get('id')
    exhibition = None
    excursion = None

    logger.debug(f"Параметры запроса: type={target_type}, id={target_id}")

    if target_type == 'exh':
        exhibition = get_object_or_404(Exhibition, id=target_id)
        logger.info(f"Выбрана выставка: '{exhibition.title}' (ID: {exhibition.id})")
    elif target_type == 'exc':
        excursion = get_object_or_404(Excursion, id=target_id)
        logger.info(f"Выбрана экскурсия: '{excursion.code if hasattr(excursion, 'code') else excursion.id}' (ID: {excursion.id})")
    else:
        logger.warning(f"Некорректный тип целевого объекта: {target_type}")
        return redirect('catalog:exhibitions')

    today = timezone.localdate()

    if exhibition and exhibition.end_date < today:
        logger.warning(f"Попытка покупки билета на завершившуюся выставку '{exhibition.name}' (дата окончания: {exhibition.end_date})")
        messages.error(request, "Эта выставка уже завершилась.")
        return redirect('catalog:exhibitions')

    is_exc = excursion is not None

    if request.method == 'POST':
        form = TicketBuyForm(request.POST, is_excursion=is_exc)
        
        if form.is_valid():
            visit_date = form.cleaned_data['visit_date']
            promo_str = form.cleaned_data['promo']
            age_group = form.cleaned_data.get('age_group', Ticket.AgeGroup.ADULT)

            logger.info(f"Пользователь {request.user.username} оформляет билет: дата={visit_date}, возрастная группа={age_group}, промокод={promo_str or 'не указан'}")

            if visit_date < today:
                logger.warning(f"Попытка выбора прошедшей даты {visit_date} (сегодня {today})")
                form.add_error('visit_date', 'Нельзя выбрать прошедшую дату.')
                return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion))

            if exhibition and not (exhibition.start_date <= visit_date <= exhibition.end_date):
                logger.warning(f"Дата {visit_date} не входит в период проведения выставки '{exhibition.name}' ({exhibition.start_date} - {exhibition.end_date})")
                form.add_error('visit_date', f'Дата должна быть в период выставки: {exhibition.start_date.strftime("%d.%m.%Y")} — {exhibition.end_date.strftime("%d.%m.%Y")}.')
                return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion))

            if exhibition:
                base_price = exhibition.price_adult if age_group == Ticket.AgeGroup.ADULT else exhibition.price_child
                logger.debug(f"Базовая цена для выставки: {base_price} BYN (категория: {age_group})")
            else:
                base_price = excursion.price
                logger.debug(f"Базовая цена для экскурсии: {base_price} BYN")

            day_type = Ticket.DayType.WEEKDAY
            if visit_date.weekday() >= 5:
                day_type = Ticket.DayType.WEEKEND
                base_price = base_price * Decimal('1.15')
                logger.debug(f"Дата {visit_date} - выходной день. Применён коэффициент 1.15. Цена после наценки: {base_price} BYN")

            promo_obj = None
            if promo_str:
                logger.debug(f"Проверка промокода: {promo_str}")
                promo_obj = PromoCode.objects.filter(
                    code=promo_str, is_archived=False,
                    valid_from__lte=today, valid_to__gte=today,
                ).first()
                
                if promo_obj:
                    discount = Decimal(promo_obj.discount_percent) / Decimal('100')
                    old_price = base_price
                    base_price = base_price - (base_price * discount)
                    logger.info(f"Применён промокод '{promo_str}' со скидкой {promo_obj.discount_percent}%. Цена изменилась: {old_price} BYN -> {base_price} BYN")
                else:
                    logger.warning(f"Недействительный промокод: {promo_str}")
                    form.add_error('promo', 'Промокод недействителен, истёк или находится в архиве.')
                    return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion))

            final_price = round(base_price, 2)
            logger.info(f"Итоговая цена билета: {final_price} BYN")

            ticket = Ticket.objects.create(
                visitor=request.user.visitor,
                exhibition=exhibition,
                excursion=excursion,
                age_group=age_group,
                visit_date=visit_date,
                day_type=day_type,
                price=final_price,
                promo_code=promo_obj,
            )
            
            logger.info(f"Билет #{ticket.id} успешно создан для пользователя {request.user.username}. Сумма: {final_price} BYN")
            messages.success(request, f"Билет #{ticket.id} успешно приобретён!")
            return redirect('accounts:profile')
        else:
            logger.warning(f"Ошибка валидации формы при покупке билета: {form.errors}")
    else:
        form = TicketBuyForm(is_excursion=is_exc)

    return render(request, 'tickets/buy.html', _ctx(form, exhibition, excursion))


def _ctx(form, exhibition, excursion):
    today = timezone.localdate()
    active_promos = PromoCode.objects.filter(is_archived=False, valid_from__lte=today, valid_to__gte=today)
    promos_data = [{'code': p.code, 'discount_percent': p.discount_percent} for p in active_promos]

    return {
        'form': form,
        'exhibition': exhibition,
        'excursion': excursion,
        'promos_json': json.dumps(promos_data),
    }


@login_required
def cancel_ticket(request, pk):    
    ticket = get_object_or_404(Ticket, pk=pk, visitor=request.user.visitor)
    logger.debug(f"Найден билет #{pk}: дата посещения={ticket.visit_date}, цена={ticket.price} BYN")

    today = timezone.localdate()
    cancellation_deadline = ticket.visit_date - timedelta(days=1)

    if today < cancellation_deadline:
        ticket.delete()
        logger.info(f"Билет #{pk} успешно отменён пользователем {request.user.username}. Средства будут возвращены.")
        messages.success(request, f"Билет №{pk} успешно отменен. Средства будут возвращены банком")
    else:
        logger.warning(f"Попытка отмены билета #{pk} менее чем за 24 часа до мероприятия. Дедлайн отмены: {cancellation_deadline}, сегодня: {today}")
        messages.error(request, "Отмена невозможна: до мероприятия осталось менее 24 часов.")

    return redirect('accounts:profile')