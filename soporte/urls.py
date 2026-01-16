from django.urls import path
from . import views

app_name = 'soporte'

urlpatterns = [
    path('', views.mis_tickets, name='mis_tickets'),
    path('staff/tickets/', views.panel_soporte, name='panel_soporte'),
    path('nuevo/', views.nuevo_ticket, name='nuevo_ticket'),
    path('ticket/<str:codigo>/', views.detalle_ticket, name='detalle_ticket'),
]
