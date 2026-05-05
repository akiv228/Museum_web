from django.contrib import admin
from .models import CompanyInfo, FAQ, PrivacyPolicy, Vacancy

admin.site.site_header = "Администрирование музея"
admin.site.site_title = "Музей — админ-панель"
admin.site.index_title = "Управление данными музея"

@admin.register(CompanyInfo)
class CompanyInfoAdmin(admin.ModelAdmin):
    list_display = ("name", "updated_at")
    readonly_fields = ("updated_at",)

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "added_at")
    list_filter = ("added_at",)
    search_fields = ("question", "answer")
    date_hierarchy = "added_at"
    ordering = ("question",)

@admin.register(PrivacyPolicy)
class PrivacyPolicyAdmin(admin.ModelAdmin):
    list_display = ("title", "updated_at")
    readonly_fields = ("updated_at",)

@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ("title", "salary", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("title", "description")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)