from django.urls import re_path
from . import views

app_name = "news"

urlpatterns = [
    re_path(r'^$', views.news_list, name='list'),
    re_path(r'^(?P<pk>\d+)/$', views.news_detail, name='detail'),
]