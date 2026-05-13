import calendar
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)

def common_data(request):
    try:
        now = timezone.now()
        local_now = timezone.localtime(now) 
        user_tz = timezone.get_current_timezone_name()

        cal = calendar.TextCalendar(calendar.MONDAY)
        cal_str = cal.formatmonth(local_now.year, local_now.month)

        return {
            'current_date_local': local_now,
            'user_timezone': user_tz,
            'text_calendar': cal_str,
        }
    except Exception as e:
        logger.error(f"Ошибка в context_processors.common_data: {e}", exc_info=True)
        from django.utils import timezone as tz
        now = tz.now()
        return {
            'current_date_local': now,
            'user_timezone': 'UTC',
            'text_calendar': 'Ошибка при формировании календаря',
        }