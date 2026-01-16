from django.contrib import admin
from .models import Pago

# Register your models here.
@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('titular', 'monto', 'fecha', 'ultimos_digitos')
    search_fields = ('titular',)
    list_filter = ('fecha',)
