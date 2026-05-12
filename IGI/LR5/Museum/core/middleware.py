import zoneinfo
from django.utils import timezone
import logging


logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user if request.user.is_authenticated else "Anonymous"
        logger.info(f"Запрос: {request.method} {request.path} от пользователя: {user}")

        response = self.get_response(request)

        if response.status_code >= 400:
            logger.warning(f"Ошибка ответа: {response.status_code} для {request.path}")
        
        return response
    

class TimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tzname = request.COOKIES.get('django_timezone')
        if tzname:
            try:
                timezone.activate(zoneinfo.ZoneInfo(tzname))
            except Exception:
                timezone.deactivate()
        else:
            timezone.deactivate()
            
        return self.get_response(request)