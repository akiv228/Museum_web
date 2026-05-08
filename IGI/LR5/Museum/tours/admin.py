from django.contrib import admin
from .models import Excursion


@admin.register(Excursion)
class ExcursionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "guide", "exhibition", "group_size", "price")
    list_filter = ("exhibition", "guide")
    search_fields = ("code", "name", "description")