from django.urls import re_path
from . import views

app_name = "core"

urlpatterns = [
    #  корень сайта 
    re_path(r'^$', views.home, name='home'),
    re_path(r'^about/$', views.about, name='about'),
    re_path(r'^faq/$', views.faq_list, name='faq'),
    re_path(r'^vacancies/$', views.vacancies_list, name='vacancies'),
    re_path(r'^privacy/$', views.privacy_policy, name='privacy'),
    re_path(r'^analytics/$', views.superuser_analytics, name='analytics'),
]