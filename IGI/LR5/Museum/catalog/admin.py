from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from .models import ArtType, Hall, Exhibit, Exhibition, Exposition

class ExhibitInline(admin.TabularInline):
    model = Exhibit
    extra = 0
    fields = ("name", "art_type", "curator", "received_at")
    show_change_link = True

@admin.register(ArtType)
class ArtTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "exhibits_count")
    search_fields = ("name",)

    @admin.display(description=_("Экспонатов"))
    def exhibits_count(self, obj) -> int:
        return obj.exhibits.count()

@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "floor", "area", "exhibits_count")
    list_filter = ("floor",)
    search_fields = ("name", "number")
    inlines = [ExhibitInline]

    @admin.display(description=_("Экспонатов"))
    def exhibits_count(self, obj) -> int:
        return obj.exhibits.count()

@admin.register(Exhibit)
class ExhibitAdmin(admin.ModelAdmin):
    list_display = ("name", "art_type", "hall", "curator", "received_at", "photo_thumb")
    list_filter = ("art_type", "hall", "received_at")
    search_fields = ("name", "author", "description")
    date_hierarchy = "received_at"
    list_per_page = 25

    @admin.display(description=_("Фото"))
    def photo_thumb(self, obj) -> str:
        if obj.photo:
            return format_html('<img src="{}" style="height:40px;border-radius:4px;" />', obj.photo.url)
        return "—"

@admin.register(Exhibition)
class ExhibitionAdmin(admin.ModelAdmin):
    list_display = ("title", "start_date", "end_date", "exhibits_count", "halls_list")
    list_filter = ("start_date", "end_date")
    search_fields = ("title", "description")
    filter_horizontal = ("exhibits", "halls")
    date_hierarchy = "start_date"

    @admin.display(description=_("Экспонатов"))
    def exhibits_count(self, obj) -> int:
        return obj.exhibits.count()

    @admin.display(description=_("Залы"))
    def halls_list(self, obj) -> str:
        return ", ".join(str(h.number) for h in obj.halls.all()) or "—"
    

@admin.register(Exposition)
class ExpositionAdmin(admin.ModelAdmin):
    list_display = ("title", "exhibits_count", "halls_list")
    search_fields = ("title", "description")
    filter_horizontal = ("exhibits", "halls")

    @admin.display(description="Экспонатов")
    def exhibits_count(self, obj) -> int:
        return obj.exhibits.count()

    @admin.display(description="Залы")
    def halls_list(self, obj) -> str:
        return ", ".join(str(h.number) for h in obj.halls.all()) or "—"