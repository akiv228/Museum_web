from django.urls import re_path
from . import views

app_name = "accounts"

urlpatterns = [
    re_path(r'^contacts/$', views.contacts_list, name='contacts'),
]