from django.urls import re_path
from . import views

app_name = "accounts"

urlpatterns = [
    re_path(r'^contacts/$', views.contacts_list, name='contacts'),
    re_path(r'^register/$', views.register_visitor, name='register'),
    re_path(r'^profile/$', views.profile_view, name='profile'),
    re_path(r'^employees-list/$', views.employee_list_admin, name='employee-list'),
    re_path(r'^employee/(?P<pk>\d+)/$', views.employee_detail_admin, name='employee-detail'),
    re_path(r'^employee/add/$', views.employee_create_admin, name='employee-create'),
    re_path(r'^employee/(?P<pk>\d+)/edit/$', views.employee_edit_admin, name='employee-edit'),
    re_path(r'^employee/(?P<pk>\d+)/delete/$', views.employee_delete_admin, name='employee-delete'),
]