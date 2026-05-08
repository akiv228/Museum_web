from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")), 
    path("news/", include("news.urls")),
    path("accounts/", include("accounts.urls")),
    path("auth/", include("django.contrib.auth.urls")), 
    path("reviews/", include("reviews.urls")),
    path("catalog/", include("catalog.urls")),
    path("tickets/", include("tickets.urls")),
    path("tours/", include("tours.urls")),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

