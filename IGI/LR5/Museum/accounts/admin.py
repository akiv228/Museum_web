from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Position, Employee, Visitor
from tickets.models import Ticket
from reviews.models import Review

class TicketInline(admin.TabularInline):
    model = Ticket
    extra = 0
    fields = ("visit_date", "excursion", "day_type", "price", "promo_code", "purchased_at")
    readonly_fields = ("purchased_at",)
    show_change_link = True

class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ("rating", "text", "created_at")
    readonly_fields = ("created_at",)
    show_change_link = True

@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("title", "salary", "employees_count")
    search_fields = ("title",)

    @admin.display(description=_("Сотрудников"))
    def employees_count(self, obj) -> int:
        return obj.employees.count()

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "hall", "phone", "age", "photo_thumb")
    list_filter = ("position", "hall")
    search_fields = ("last_name", "first_name", "middle_name", "phone", "email")
    autocomplete_fields = ("user",)
    
    fieldsets = (
        (_("Учётная запись"), {"fields": ("user",)}),
        (_("Личные данные"), {"fields": ("last_name", "first_name", "middle_name", "birth_date", "phone", "email", "photo")}),
        (_("Работа"), {"fields": ("position", "hall", "duties", "hired_at")}),
    )

    @admin.display(description=_("ФИО"), ordering="last_name")
    def full_name(self, obj) -> str:
        return obj.full_name

    @admin.display(description=_("Возраст"))
    def age(self, obj) -> int:
        today = timezone.localdate()
        return today.year - obj.birth_date.year - ((today.month, today.day) < (obj.birth_date.month, obj.birth_date.day))

    @admin.display(description=_("Фото"))
    def photo_thumb(self, obj) -> str:
        if obj.photo:
            return format_html('<img src="{}" style="height:40px;border-radius:50%;" />', obj.photo.url)
        return "—"

@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "phone", "age")
    search_fields = ("last_name", "first_name", "phone", "user__username")
    autocomplete_fields = ("user",)
    inlines = [TicketInline, ReviewInline] 

    @admin.display(description=_("Возраст"))
    def age(self, obj) -> int:
        today = timezone.localdate()
        return today.year - obj.birth_date.year - ((today.month, today.day) < (obj.birth_date.month, obj.birth_date.day))