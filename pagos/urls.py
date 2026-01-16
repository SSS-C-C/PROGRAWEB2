from django.urls import path
from . import views

urlpatterns = [
    path('', views.pago, name='pago'),
    path('exito/<int:pago_id>/', views.exito, name='exito'),
]
