from django.urls import re_path
from . import views

app_name = "tours"

urlpatterns = [
    re_path(r'^$', views.excursion_list, name='list'),
]