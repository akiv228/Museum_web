import calendar
from django.utils import timezone

def common_data(request):
    now = timezone.now() # Текущее время в UTC
    local_now = timezone.localtime(now) # Локальное время пользователя
    user_tz = timezone.get_current_timezone_name()

    # Генерация текстового календаря на текущий месяц (понедельник - первый день)
    cal = calendar.TextCalendar(calendar.MONDAY)
    cal_str = cal.formatmonth(local_now.year, local_now.month)

    return {
        'current_date_local': local_now,
        'user_timezone': user_tz,
        'text_calendar': cal_str,
    }