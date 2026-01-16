from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html, mark_safe
from .models import Cliente, CategoriaTicket, Ticket, InteraccionTicket

class SLAVencidoFilter(admin.SimpleListFilter):
    title = 'SLA Vencido'
    parameter_name = 'sla_vencido'

    def lookups(self, request, model_admin):
        return (
            ('si', 'Sí'),
            ('no', 'No'),
        )

    def queryset(self, request, queryset):
        now = timezone.now()
        if self.value() == 'si':
            return queryset.filter(vencimiento_sla__lt=now).exclude(estado='CERRADO')
        if self.value() == 'no':
            return queryset.filter(vencimiento_sla__gte=now)
        return queryset

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('razon_social', 'nit', 'contacto_email', 'activo')
    search_fields = ('razon_social', 'nit')
    list_filter = ('activo',)

@admin.register(CategoriaTicket)
class CategoriaTicketAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'sla_horas', 'activa')
    list_filter = ('activa',)

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        'codigo', 
        'cliente', 
        'categoria', 
        'prioridad', 
        'estado', 
        'creado_en', 
        'vencimiento_sla', 
        'sla_vencido_indicador'
    )
    list_filter = ('estado', 'prioridad', 'categoria', SLAVencidoFilter)
    search_fields = ('codigo', 'cliente__nit', 'titulo')
    ordering = ('estado', 'vencimiento_sla')
    
    # Indicador visual para SLA vencido
    def sla_vencido_indicador(self, obj):
        now = timezone.now()
        if obj.estado != 'CERRADO' and obj.vencimiento_sla and obj.vencimiento_sla < now:
            return format_html('<span style="color: red; font-weight: bold;">{}</span>', 'VENCIDO')
        elif obj.estado == 'CERRADO':
            return format_html('<span style="color: gray;">{}</span>', 'Cerrado')
        return format_html('<span style="color: green;">{}</span>', 'En tiempo')
    
    sla_vencido_indicador.short_description = 'Estado SLA'

@admin.register(InteraccionTicket)
class InteraccionTicketAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'autor_tipo', 'creado_en')
    search_fields = ('ticket__codigo',)
