import io
import urllib, base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import timedelta
import statistics 
import logging

from django.shortcuts import render
from django.db.models import Count, Q, Sum  
from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test

from .models import CompanyInfo, FAQ, Vacancy, PrivacyPolicy
from news.models import News  
from core.api_utils import get_met_masterpiece 
from catalog.models import Hall, Exhibit
from accounts.models import Employee, Visitor 
from tours.models import Excursion
from tickets.models import Ticket

logger = logging.getLogger(__name__)


def home(request):
    latest_news = News.objects.first() 
    
    masterpiece = None
    if request.user.is_authenticated:
        masterpiece = get_met_masterpiece()
        if masterpiece:
            logger.info(f"Пользователь {request.user.username} просматривает шедевр дня")
        else:
            logger.warning(f"Не удалось загрузить шедевр дня для пользователя {request.user.username}")

    return render(request, "core/home.html", {
        "news": latest_news,
        "masterpiece": masterpiece
    })

def about(request):
    info = CompanyInfo.objects.first()
    if not info:
        logger.warning("Данные о компании не найдены в БД")
    return render(request, "core/about.html", {"info": info})

def faq_list(request):
    faqs = FAQ.objects.all()
    return render(request, "core/faq.html", {"faqs": faqs})

def vacancies_list(request):
    vacs = Vacancy.objects.filter(is_active=True)
    logger.info(f"Запрошен список вакансий, найдено активных: {vacs.count()}")
    return render(request, "core/vacancies.html", {"vacancies": vacs})

def privacy_policy(request):
    policy = PrivacyPolicy.objects.first()
    return render(request, "core/privacy.html", {"policy": policy})

@user_passes_test(lambda u: u.is_superuser)
def superuser_analytics(request):
    logger.info(f"Суперпользователь {request.user.username} запросил страницу аналитики")
    context = {}
    today = timezone.localdate()

    date_after = request.GET.get('date_after')
    if not date_after:
        date_after = (today - timedelta(days=365*10)).strftime('%Y-%m-%d')
    
    halls_stats = Hall.objects.annotate(
        new_exhibits_count=Count('exhibits', filter=Q(exhibits__received_at__gte=date_after))
    )
    
    plt.figure(figsize=(8, 4))
    hall_names = [h.name for h in halls_stats]
    exhibit_counts = [h.new_exhibits_count for h in halls_stats]
    
    plt.bar(hall_names, exhibit_counts, color='#4CAF50')
    plt.title(f'Поступления экспонатов после {date_after}')
    plt.ylabel('Количество')
    plt.xticks(rotation=15, ha='right')
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image_png = buf.getvalue()
    buf.close()
    context['chart_halls'] = base64.b64encode(image_png).decode('utf-8')
    context['date_after'] = date_after


    search_q = request.GET.get('search_q', '')
    sort_by = request.GET.get('sort_by', '-received_at')
    recent_only = request.GET.get('recent_only') == 'on'

    exhibits_qs = Exhibit.objects.select_related('art_type', 'curator').all()

    if recent_only:
        six_months_ago = today - timedelta(days=180)
        exhibits_qs = exhibits_qs.filter(received_at__gte=six_months_ago)

    if search_q:
        exhibits_qs = exhibits_qs.filter(
            Q(name__icontains=search_q) |
            Q(art_type__name__icontains=search_q) |
            Q(curator__last_name__icontains=search_q)
        )
        if exhibits_qs.exists():
            logger.info(f"Поиск экспонатов: '{search_q}', найдено {exhibits_qs.count()} результатов")

    if sort_by in ['name', '-name', 'received_at', '-received_at', 'art_type__name']:
        exhibits_qs = exhibits_qs.order_by(sort_by)

    context['exhibits_list'] = exhibits_qs
    context['search_q'] = search_q
    context['sort_by'] = sort_by
    context['recent_only'] = recent_only


    floor_num = request.GET.get('floor_num', '')
    context['floor_num'] = floor_num
    
    if floor_num and floor_num.isdigit():
        context['floor_employees'] = Employee.objects.filter(
            curated_exhibits__hall__floor=int(floor_num)
        ).distinct().select_related('position')
        logger.info(f"Фильтр сотрудников по этажу {floor_num}, найдено {context['floor_employees'].count()}")
    else:
        context['floor_employees'] = Employee.objects.select_related('position').all()


    season_map = {
        'winter': [12, 1, 2],
        'spring': [3, 4, 5],
        'summer': [6, 7, 8],
        'autumn': [9, 10, 11]
    }
    selected_season = request.GET.get('season', 'all')

    base_tickets = Ticket.objects.filter(excursion__isnull=False, visit_date__isnull=False).select_related('excursion', 'visitor')

    if selected_season == 'all':
        season_tickets = base_tickets.order_by('-visit_date')
    else:
        months = season_map.get(selected_season, [])
        season_tickets = base_tickets.filter(visit_date__month__in=months).order_by('-visit_date')
    
    context['season_excursions'] = season_tickets
    context['selected_season'] = selected_season
    context['season_count'] = season_tickets.count()

    total_winter = base_tickets.filter(visit_date__month__in=[12, 1, 2]).count()
    total_spring = base_tickets.filter(visit_date__month__in=[3, 4, 5]).count()
    total_summer = base_tickets.filter(visit_date__month__in=[6, 7, 8]).count()
    total_autumn = base_tickets.filter(visit_date__month__in=[9, 10, 11]).count()

    plt.figure(figsize=(4, 4))
    if sum([total_winter, total_spring, total_summer, total_autumn]) == 0:
        plt.pie([1], labels=['Нет данных'], colors=['#cccccc'])
    else:
        plt.pie([total_winter, total_spring, total_summer, total_autumn], 
                labels=['Зима', 'Весна', 'Лето', 'Осень'], 
                autopct='%1.1f%%', 
                colors=['#00BCD4', '#8BC34A', '#FFEB3B', '#FF9800'])
    plt.title('Бронирования по сезонам (Всего)')
    
    buf2 = io.BytesIO()
    plt.savefig(buf2, format='png')
    buf2.seek(0)
    context['chart_seasons'] = base64.b64encode(buf2.getvalue()).decode('utf-8')
    buf2.close()
    
    plt.close('all')

    visitors = Visitor.objects.annotate(
        total_spent=Sum('tickets__price')
    ).order_by('last_name', 'first_name')

    ages = []
    for v in visitors:
        if v.birth_date:
            age = today.year - v.birth_date.year - ((today.month, today.day) < (v.birth_date.month, v.birth_date.day))
            ages.append(age)
            v.calculated_age = age 

    if ages:
        context['age_mean'] = round(statistics.mean(ages), 1)
        context['age_median'] = round(statistics.median(ages), 1)
    else:
        context['age_mean'] = context['age_median'] = 0

    ticket_prices = list(Ticket.objects.values_list('price', flat=True))
    if ticket_prices:
        prices_float = [float(p) for p in ticket_prices]
        context['sales_mean'] = round(statistics.mean(prices_float), 2)
        context['sales_median'] = round(statistics.median(prices_float), 2)
        try:
            context['sales_mode'] = round(statistics.mode(prices_float), 2)
        except statistics.StatisticsError:
            context['sales_mode'] = "Несколько значений"
    else:
        context['sales_mean'] = context['sales_median'] = context['sales_mode'] = 0

    context['visitors_list'] = visitors

    return render(request, 'core/analytics.html', context)