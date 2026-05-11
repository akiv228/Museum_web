from django.urls import re_path
from . import views

app_name = "tickets"

urlpatterns = [
    re_path(r'^promos/$', views.promos_view, name='promos'),
    re_path(r'^buy/$', views.buy_ticket, name='buy'),
    re_path(r'^ticket/(?P<pk>\d+)/cancel/$', views.cancel_ticket, name='cancel'),
]