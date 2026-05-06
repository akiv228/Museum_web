from django.urls import re_path
from . import views

app_name = "tickets"

urlpatterns = [
    re_path(r'^pricing/$', views.pricing_view, name='pricing'),
]