from django.urls import re_path
from . import views

app_name = "accounts"

urlpatterns = [
    re_path(r'^contacts/$', views.contacts_list, name='contacts'),
    re_path(r'^register/$', views.register_visitor, name='register'),
    re_path(r'^profile/$', views.profile_view, name='profile'),
]