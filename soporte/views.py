from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Ticket, Cliente, InteraccionTicket
from .forms import FormTicket, FormInteraccionTicket 
import uuid
from django.db.models import Case, When, Value, IntegerField
from django.core.exceptions import ValidationError

# Vista para Clientes
def mis_tickets(request):
    # Por ahora muestra todos. 
    tickets = Ticket.objects.all().order_by('-creado_en') 
    # Solo mostrar boton si NO es staff
    display_btn = not request.user.is_staff

    return render(request, 'soporte/lista_tickets.html', {
        'tickets': tickets, 
        'titulo': 'Mis Tickets',
        'mostrar_btn_nuevo': display_btn
    })

# Vista para Soporte
def panel_soporte(request):
    if not request.user.is_staff:
        messages.error(request, "Acceso denegado. Área exclusiva de soporte.")
        return redirect('soporte:mis_tickets')
        
    from django.db.models import Case, When, Value, IntegerField
    
    tickets = Ticket.objects.all().annotate(
        prioridad_val=Case(
            When(prioridad='CRITICA', then=Value(1)),
            When(prioridad='ALTA', then=Value(2)),
            When(prioridad='MEDIA', then=Value(3)),
            When(prioridad='BAJA', then=Value(4)),
            default=Value(5),
            output_field=IntegerField(),
        )
    ).order_by('prioridad_val', 'vencimiento_sla')

    return render(request, 'soporte/lista_tickets.html', {
        'tickets': tickets, 
        'titulo': 'Panel de Soporte | Todos los Tickets',
        'mostrar_btn_nuevo': False
    })

def nuevo_ticket(request):
    # Solo mostrar boton si NO es staff
    if request.user.is_staff:
        return redirect('soporte:panel_soporte')

    if request.method == 'POST':
        form = FormTicket(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            
            # Generar codigo secuencial T-XXX
            if not ticket.codigo: 
                last_ticket = Ticket.objects.filter(codigo__startswith='T-').order_by('-pk').first()
                if last_ticket:
                    try:
                        last_number = int(last_ticket.codigo.split('-')[1])
                        new_number = last_number + 1
                    except (IndexError, ValueError):
                        new_number = Ticket.objects.count() + 1
                else:
                    new_number = 1
                ticket.codigo = f"T-{new_number:03d}"
            
            ticket.save()
            messages.success(request, f'Ticket {ticket.codigo} creado exitosamente.')
            return redirect('soporte:detalle_ticket', codigo=ticket.codigo)
    else:
        form = FormTicket()
    
    return render(request, 'soporte/nuevo_ticket.html', {'form': form})

def detalle_ticket(request, codigo):
    ticket = get_object_or_404(Ticket, codigo=codigo)
    interacciones = ticket.interaccionticket_set.all().order_by('creado_en')
    es_soporte = request.user.is_staff
    form_interaccion = FormInteraccionTicket()

    if request.method == 'POST':
        form_interaccion = FormInteraccionTicket(request.POST)
        if form_interaccion.is_valid():
            interaccion = form_interaccion.save(commit=False)
            interaccion.ticket = ticket
            interaccion.autor_tipo = 'SOPORTE' if es_soporte else 'CLIENTE'
            interaccion.save()
            
            # Si es soporte y el form tiene nuevo_estado, procesamos el cambio de estado
            if es_soporte:
                nuevo_estado = form_interaccion.cleaned_data.get('nuevo_estado')
                if nuevo_estado:
                    if nuevo_estado == 'CERRADO':
                        # Intentamos cerrar validando las reglas de negocio
                        ticket.estado = 'CERRADO'
                        try:
                            # Forzar validacion del modelo (clean) para verificar 1 msg de soporte
                            ticket.clean()
                            ticket.save()
                        except ValidationError as e:
                            # Revertir estado si falla la validacion
                            ticket.estado = 'EN_PROCESO'
                            messages.error(request, f"Error al cerrar: {e.message_dict.get('estado', [str(e)])[0]}")
                    else:
                        # Otros estados
                        if nuevo_estado != ticket.estado:
                            ticket.estado = nuevo_estado
                            ticket.save()

            messages.success(request, 'Mensaje agregado.')
            return redirect('soporte:detalle_ticket', codigo=ticket.codigo)

    return render(request, 'soporte/detalle_ticket.html', {
        'ticket': ticket,
        'interacciones': interacciones,
        'form': form_interaccion,
        'es_soporte': es_soporte
    })
