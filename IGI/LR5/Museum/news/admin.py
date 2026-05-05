from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from .models import News

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "published_at", "image_thumb")
    list_filter = ("published_at", "author")
    search_fields = ("title", "summary", "content")
    date_hierarchy = "published_at"

    @admin.display(description=_("Картинка"))
    def image_thumb(self, obj) -> str:
        if obj.image:
            return format_html('<img src="{}" style="height:40px;border-radius:4px;" />', obj.image.url)
        return "—"