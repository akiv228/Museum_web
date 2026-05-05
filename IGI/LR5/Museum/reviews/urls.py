from django.urls import re_path
from . import views

app_name = "reviews"

urlpatterns = [
    re_path(r'^$', views.review_list, name='list'),
]