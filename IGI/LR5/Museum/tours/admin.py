import logging
from django.contrib import admin
from .models import Excursion

logger = logging.getLogger(__name__)


@admin.register(Excursion)
class ExcursionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "guide", "exhibition", "group_size", "price")
    list_filter = ("exhibition", "guide")
    search_fields = ("code", "name", "description")

    def save_model(self, request, obj, form, change):
        if change:
            logger.info(f"Администратор {request.user.username} изменил экскурсию #{obj.id} ({obj.code})")
        else:
            logger.info(f"Администратор {request.user.username} создал новую экскурсию: {obj.code} - {obj.name}")
        super().save_model(request, obj, form, change)

    def delete_model(self, request, obj):
        logger.info(f"Администратор {request.user.username} удалил экскурсию #{obj.id} ({obj.code} - {obj.name})")
        super().delete_model(request, obj)