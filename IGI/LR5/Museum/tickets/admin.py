from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import PromoCode, Ticket

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "valid_from", "valid_to", "is_archived", "active_badge")
    list_filter = ("is_archived", "valid_from", "valid_to")
    search_fields = ("code",)
    date_hierarchy = "valid_to"

    @admin.display(description=_("Статус"), boolean=True)
    def active_badge(self, obj) -> bool:
        return obj.is_active

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "visitor", "excursion", "visit_date", "day_type", "price", "promo_code")
    list_filter = ("day_type", "visit_date", "promo_code")
    search_fields = ("visitor__last_name", "visitor__first_name", "excursion__code")
    # date_hierarchy = "visit_date"
    # readonly_fields = ("purchased_at",)