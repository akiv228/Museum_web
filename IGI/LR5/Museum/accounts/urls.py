from django.urls import re_path
from . import views

app_name = "accounts"

urlpatterns = [
    re_path(r'^contacts/$', views.contacts_list, name='contacts'),
    re_path(r'^register/$', views.register_visitor, name='register'),
    re_path(r'^profile/$', views.profile_view, name='profile'),
    re_path(r'^employees-list/$', views.employee_list_admin, name='employee-list'),
    re_path(r'^employee/(?P<pk>\d+)/$', views.employee_detail_admin, name='employee-detail'),
]