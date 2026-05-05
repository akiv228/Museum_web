from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("visitor", "rating", "short_text", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("visitor__last_name", "visitor__first_name", "text")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)

    @admin.display(description=_("Текст"))
    def short_text(self, obj) -> str:
        return (obj.text[:60] + "…") if len(obj.text) > 60 else obj.text