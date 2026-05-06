from django.shortcuts import render
from django.db.models import Q
from .models import Exhibit, Hall, Exhibition 

def exhibit_list(request):
    """Список экспонатов с поиском и сортировкой."""
    
    # Получаем параметры из URL (например: ?q=картина&sort=-received_at)
    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name') # По умолчанию сортируем по названию (А-Я)

    # Достаем все экспонаты, сразу подтягивая связанные таблицы для оптимизации
    exhibits = Exhibit.objects.select_related('art_type', 'hall').all()

    # ПОИСК
    if query:
        exhibits = exhibits.filter(
            Q(name__icontains=query) |          # Поиск по названию
            Q(author__icontains=query) |        # Поиск по автору
            Q(art_type__name__icontains=query)  # Поиск по виду искусства
        )

    # СОРТИРОВКА (Защита: разрешаем сортировать только по конкретным полям)
    valid_sort_fields = ['name', '-name', 'received_at', '-received_at', 'created_year', '-created_year']
    if sort_by in valid_sort_fields:
        exhibits = exhibits.order_by(sort_by)

    context = {
        'exhibits': exhibits,
        'query': query,
        'sort_by': sort_by,
    }
    return render(request, 'catalog/exhibits.html', context)

def hall_list(request):
    """Список залов музея."""
    # Подтягиваем залы вместе с количеством их экспонатов
    halls = Hall.objects.prefetch_related('exhibits').all()
    return render(request, 'catalog/halls.html', {'halls': halls})


def exhibition_list(request):
    """Список выставок с фото экспонатов (Для всех пользователей)"""
    # Подтягиваем выставки вместе со связанными экспонатами для оптимизации БД
    exhibitions = Exhibition.objects.prefetch_related('exhibits').all()
    return render(request, 'catalog/exhibitions.html', {'exhibitions': exhibitions})