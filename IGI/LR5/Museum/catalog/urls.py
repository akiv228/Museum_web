from django.urls import re_path
from . import views

app_name = "catalog"

urlpatterns = [
    re_path(r'^exhibits/$', views.exhibit_list, name='exhibits'),
    re_path(r'^halls/$', views.hall_list, name='halls'),
    re_path(r'^exhibitions/$', views.exhibition_list, name='exhibitions'),
    re_path(r'^exhibit/(?P<pk>\d+)/$', views.ExhibitDetailView.as_view(), name='exhibit-detail'),
    re_path(r'^hall/(?P<pk>\d+)/$', views.HallDetailView.as_view(), name='hall-detail'),
    re_path(r'^exhibition/(?P<pk>\d+)/$', views.ExhibitionDetailView.as_view(), name='exhibition-detail'),
    re_path(r'^exhibit/add/$', views.exhibit_create, name='exhibit-create'),
    re_path(r'^exhibit/(?P<pk>\d+)/edit/$', views.exhibit_edit, name='exhibit-edit'),
    re_path(r'^exhibit/(?P<pk>\d+)/delete/$', views.exhibit_delete, name='exhibit-delete'),
    re_path(r'^expositions/$', views.exposition_list, name='expositions'),
]