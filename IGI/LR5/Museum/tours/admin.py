from django.contrib import admin
from .models import Excursion

@admin.register(Excursion)
class ExcursionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "guide", "exhibition", "date_held", "group_size", "price")
    list_filter = ("exhibition", "guide", "date_held")
    search_fields = ("code", "name")
    date_hierarchy = "date_held"