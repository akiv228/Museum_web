from django.db.models import Q, Count
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.views.generic import DetailView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import timedelta
from django.utils import timezone

from core.api_utils import get_exchange_rates 
from .models import Exhibit, Hall, Exhibition 
from .forms import ExhibitForm
from .models import Exposition 


import logging
logger = logging.getLogger(__name__)

@login_required
def exhibit_create(request):
    logger.info(f"Пользователь {request.user.username} пытается создать новый экспонат")
    
    if not (hasattr(request.user, 'employee') or request.user.is_superuser):
        logger.warning(f"Пользователь {request.user.username} не имеет прав для создания экспоната")
        raise PermissionDenied

    if request.method == 'POST':
        form = ExhibitForm(request.POST, request.FILES)
        if form.is_valid():
            exhibit = form.save(commit=False)
            if not request.user.is_superuser:
                exhibit.curator = request.user.employee
                logger.debug(f"Автоматически назначен куратор {request.user.employee} для нового экспоната")
            exhibit.save()
            logger.info(f"Пользователь {request.user.username} создал экспонат ID={exhibit.pk} '{exhibit.name}'")
            messages.success(request, "Экспонат успешно добавлен.")
            return redirect('catalog:exhibit-detail', pk=exhibit.pk)
        else:
            logger.warning(f"Пользователь {request.user.username} отправил невалидную форму создания экспоната: {form.errors}")
    else:
        initial_data = {}
        if hasattr(request.user, 'employee'):
            initial_data['curator'] = request.user.employee
            logger.debug(f"Начальные данные формы: куратор {request.user.employee}")
        form = ExhibitForm(initial=initial_data, user=request.user)

    return render(request, 'catalog/exhibit_form.html', {'form': form, 'title': 'Добавление экспоната'})


@login_required
def exhibit_edit(request, pk):
    logger.info(f"Пользователь {request.user.username} пытается редактировать экспонат ID={pk}")
    
    exhibit = get_object_or_404(Exhibit, pk=pk)
    
    is_curator = hasattr(request.user, 'employee') and exhibit.curator == request.user.employee
    if not (request.user.is_superuser or is_curator):
        logger.warning(f"Пользователь {request.user.username} не имеет прав на редактирование экспоната ID={pk} (куратор: {exhibit.curator})")
        messages.error(request, "Вы можете редактировать только свои экспонаты.")
        return redirect('catalog:exhibits')

    if request.method == 'POST':
        form = ExhibitForm(request.POST, request.FILES, instance=exhibit, user=request.user)
        if form.is_valid():
            form.save()
            logger.info(f"Пользователь {request.user.username} обновил экспонат ID={pk} '{exhibit.name}'")
            messages.success(request, "Данные обновлены.")
            return redirect('catalog:exhibit-detail', pk=exhibit.pk)
        else:
            logger.warning(f"Пользователь {request.user.username} отправил невалидную форму редактирования экспоната ID={pk}: {form.errors}")
    else:
        form = ExhibitForm(instance=exhibit, user=request.user)

    return render(request, 'catalog/exhibit_form.html', {'form': form, 'title': 'Редактирование', 'exhibit': exhibit})

@login_required
def exhibit_delete(request, pk):
    logger.info(f"Пользователь {request.user.username} пытается удалить экспонат ID={pk}")
    
    if not request.user.is_superuser:
        logger.warning(f"Пользователь {request.user.username} не является суперпользователем - удаление экспоната ID={pk} запрещено")
        raise PermissionDenied

    exhibit = get_object_or_404(Exhibit, pk=pk)
    if request.method == 'POST':
        exhibit_name = exhibit.name
        exhibit.delete()
        logger.info(f"Пользователь {request.user.username} удалил экспонат ID={pk} '{exhibit_name}'")
        messages.success(request, "Экспонат удален.")
        return redirect('catalog:exhibits')
    
    return render(request, 'catalog/exhibit_confirm_delete.html', {'exhibit': exhibit})


@login_required
def exhibit_list(request):
    logger.info(f"Пользователь {request.user.username} запросил список экспонатов")
    
    if not (hasattr(request.user, 'employee') or request.user.is_superuser):
        logger.warning(f"Пользователь {request.user.username} не имеет доступа к списку экспонатов")
        raise PermissionDenied("Доступ к каталогу экспонатов разрешен только персоналу музея.")

    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name') 
    recent_only = request.GET.get('recent_only') == 'on' 

    logger.debug(f"Параметры фильтрации: query='{query}', sort_by='{sort_by}', recent_only={recent_only}")

    exhibits = Exhibit.objects.select_related('art_type', 'hall', 'curator').all()

    if query:
        exhibits = exhibits.filter(
            Q(name__icontains=query) |         
            Q(author__icontains=query) |       
            Q(art_type__name__icontains=query)  
        )
        logger.debug(f"Поиск по запросу '{query}' найден {exhibits.count()} экспонатов")

    if recent_only:
        six_months_ago = timezone.localdate() - timedelta(days=180)
        exhibits = exhibits.filter(received_at__gte=six_months_ago)
        logger.debug(f"Фильтр 'только за последние 6 месяцев' оставил {exhibits.count()} экспонатов")

    valid_sort_fields = ['name', '-name', 'received_at', '-received_at', 'created_year', '-created_year']
    if sort_by in valid_sort_fields:
        exhibits = exhibits.order_by(sort_by)
        logger.debug(f"Сортировка по '{sort_by}'")

    context = {
        'exhibits': exhibits,
        'query': query,
        'sort_by': sort_by,
        'recent_only': recent_only,
    }
    
    logger.info(f"Пользователь {request.user.username} получил {exhibits.count()} экспонатов")
    return render(request, 'catalog/exhibits.html', context)


def hall_list(request):
    logger.info(f"Пользователь {request.user.username if request.user.is_authenticated else 'Аноним'} запросил список залов")
    
    query = request.GET.get('q', '')
    date_after = request.GET.get('date_after', '')
    sort_by = request.GET.get('sort', 'number')

    is_staff = request.user.is_authenticated and (hasattr(request.user, 'employee') or request.user.is_superuser)
    logger.debug(f"Пользователь {'является сотрудником' if is_staff else 'не является сотрудником'}")

    halls = Hall.objects.all()

    if query:
        halls = halls.filter(name__icontains=query)
        logger.debug(f"Поиск по названию '{query}' найден {halls.count()} залов")

    valid_sorts = ['number', '-number', 'floor', '-floor', 'area', '-area']

    if is_staff:
        valid_sorts.append('-display_exhibits_count') 
        
        if date_after:
            halls = halls.annotate(
                display_exhibits_count=Count('exhibits', filter=Q(exhibits__received_at__gte=date_after))
            )
            logger.debug(f"Фильтр залов по дате поступления экспонатов после {date_after}")
        else:
            halls = halls.annotate(display_exhibits_count=Count('exhibits'))

    if sort_by in valid_sorts:
        halls = halls.order_by(sort_by)
        logger.debug(f"Сортировка по '{sort_by}'")

    logger.info(f"Пользователь {request.user.username if request.user.is_authenticated else 'Аноним'} получил {halls.count()} залов")
    return render(request, 'catalog/halls.html', {
        'halls': halls,
        'query': query,
        'date_after': date_after,
        'sort_by': sort_by,
        'is_staff': is_staff
    })

def exhibition_list(request):
    logger.info(f"Пользователь {request.user.username if request.user.is_authenticated else 'Аноним'} запросил список выставок")
    
    exhibitions = Exhibition.objects.prefetch_related('exhibits').all()
    
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    is_staff = request.user.is_authenticated and (hasattr(request.user, 'employee') or request.user.is_superuser)
    
    if request.user.is_authenticated:
        try:
            rates = get_exchange_rates()
            logger.debug(f"Получены курсы валют: USD={rates['USD']}, EUR={rates['EUR']}")
            for exh in exhibitions:
                exh.adult_usd = round(exh.price_adult / rates['USD'], 2)
                exh.adult_eur = round(exh.price_adult / rates['EUR'], 2)
                exh.child_usd = round(exh.price_child / rates['USD'], 2)
                exh.child_eur = round(exh.price_child / rates['EUR'], 2)
        except Exception as e:
            logger.error(f"Ошибка при получении курсов валют: {e}")

    logger.info(f"Пользователь {request.user.username if request.user.is_authenticated else 'Аноним'} получил {exhibitions.count()} выставок")
    return render(request, 'catalog/exhibitions.html', {
        'exhibitions': exhibitions,
        'is_visitor': is_visitor,
        'is_staff': is_staff
    })


def exposition_list(request):
    expositions = Exposition.objects.prefetch_related('exhibits').all()
    
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    is_staff = request.user.is_authenticated and (hasattr(request.user, 'employee') or request.user.is_superuser)
    
    if request.user.is_authenticated:
        from core.api_utils import get_exchange_rates
        rates = get_exchange_rates()
        for expo in expositions:
            expo.adult_usd = round(expo.price_adult / rates['USD'], 2)
            expo.adult_eur = round(expo.price_adult / rates['EUR'], 2)
            expo.child_usd = round(expo.price_child / rates['USD'], 2)
            expo.child_eur = round(expo.price_child / rates['EUR'], 2)

    return render(request, 'catalog/expositions.html', {
        'expositions': expositions,
        'is_visitor': is_visitor,
        'is_staff': is_staff
    })

class ExhibitDetailView(UserPassesTestMixin, DetailView):
    model = Exhibit
    template_name = 'catalog/exhibit_detail.html'
    context_object_name = 'exhibit'

    def test_func(self):
        has_access = self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)
        if not has_access:
            logger.warning(f"Пользователь {self.request.user.username if self.request.user.is_authenticated else 'Аноним'} пытался получить доступ к деталям экспоната без прав")
        else:
            logger.info(f"Пользователь {self.request.user.username} просматривает детали экспоната")
        return has_access


class HallDetailView(UserPassesTestMixin, DetailView):
    model = Hall
    template_name = 'catalog/hall_detail.html'
    context_object_name = 'hall'

    def test_func(self):
        has_access = self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)
        if not has_access:
            logger.warning(f"Пользователь {self.request.user.username if self.request.user.is_authenticated else 'Аноним'} пытался получить доступ к деталям зала без прав")
        else:
            logger.info(f"Пользователь {self.request.user.username} просматривает детали зала")
        return has_access


class ExhibitionDetailView(UserPassesTestMixin, DetailView):
    model = Exhibition
    template_name = 'catalog/exhibition_detail.html'
    context_object_name = 'exhibition'

    def test_func(self):
        has_access = self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)
        if not has_access:
            logger.warning(f"Пользователь {self.request.user.username if self.request.user.is_authenticated else 'Аноним'} пытался получить доступ к деталям выставки без прав")
        else:
            logger.info(f"Пользователь {self.request.user.username} просматривает детали выставки")
        return has_access

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            rates = get_exchange_rates()
            context['usd_rate'] = rates['USD']
            context['eur_rate'] = rates['EUR']
            context['adult_usd'] = round(self.object.price_adult / rates['USD'], 2)
            context['child_usd'] = round(self.object.price_child / rates['USD'], 2)
            logger.debug(f"Для выставки '{self.object.title}' рассчитаны цены в валютах")
        except Exception as e:
            logger.error(f"Ошибка при получении курсов валют для выставки ID={self.object.pk}: {e}")
            context['usd_rate'] = None
            context['eur_rate'] = None
            context['adult_usd'] = None
            context['child_usd'] = None
        return context