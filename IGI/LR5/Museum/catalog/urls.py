from django.urls import re_path
from . import views

app_name = "catalog"

urlpatterns = [
    re_path(r'^exhibits/$', views.exhibit_list, name='exhibits'),
    re_path(r'^halls/$', views.hall_list, name='halls'),
    re_path(r'^exhibitions/$', views.exhibition_list, name='exhibitions'),
]