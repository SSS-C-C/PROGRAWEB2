from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User

class Cliente(models.Model):
    razon_social = models.CharField(max_length=200)
    nit = models.CharField(max_length=20, unique=True)
    contacto_nombre = models.CharField(max_length=100)
    contacto_telefono = models.CharField(max_length=20)
    contacto_email = models.EmailField(blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.razon_social} ({self.nit})"

class CategoriaTicket(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    sla_horas = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Tiempo objetivo de resolución en horas"
    )
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Ticket(models.Model):
    PRIORIDAD_CHOICES = [
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('ALTA', 'Alta'),
        ('CRITICA', 'Crítica'),
    ]
    ESTADO_CHOICES = [
        ('ABIERTO', 'Abierto'),
        ('EN_PROCESO', 'En Proceso'),
        ('CERRADO', 'Cerrado'),
    ]

    codigo = models.CharField(max_length=20, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    categoria = models.ForeignKey(CategoriaTicket, on_delete=models.PROTECT)
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    prioridad = models.CharField(max_length=10, choices=PRIORIDAD_CHOICES, default='BAJA')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='ABIERTO')
    asignado_a = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets_asignados')
    creado_en = models.DateTimeField(auto_now_add=True)
    vencimiento_sla = models.DateTimeField(blank=True, null=True)
    cerrado_en = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.pk:
            
            now = timezone.now()
            self.vencimiento_sla = now + timedelta(hours=self.categoria.sla_horas)
        
        if self.estado == 'CERRADO' and not self.cerrado_en:
            self.cerrado_en = timezone.now()
        elif self.estado != 'CERRADO':
            self.cerrado_en = None
        
        super().save(*args, **kwargs)

    def clean(self):
        if len(self.titulo) < 8:
            raise ValidationError({'titulo': 'El título debe tener al menos 8 caracteres.'})
        
        if len(self.descripcion) < 20:
            raise ValidationError({'descripcion': 'La descripción debe tener al menos 20 caracteres.'})

        if self.prioridad == 'CRITICA' and not self.asignado_a:
            raise ValidationError('Los tickets con prioridad CRÍTICA deben ser asignados inmediatamente.')

        if self.estado == 'CERRADO':
            if self.pk:
                soporte_msgs = self.interaccionticket_set.filter(autor_tipo='SOPORTE').exists()
                if not soporte_msgs:
                    raise ValidationError({'estado': 'No se puede cerrar el ticket sin al menos una interacción de soporte.'})
        

        if not self.pk and not self.cliente.activo:
             raise ValidationError({'cliente': 'El cliente no está activo y no puede crear tickets.'})


        if not self.pk and not self.categoria.activa:
             raise ValidationError({'categoria': 'La categoría seleccionada no está activa.'})


    @property
    def sla_vencido(self):
        if self.vencimiento_sla and self.estado != 'CERRADO':
            return timezone.now() > self.vencimiento_sla
        return False

    def __str__(self):
        return f"[{self.codigo}] {self.titulo}"

class InteraccionTicket(models.Model):
    AUTOR_TIPO_CHOICES = [
        ('CLIENTE', 'Cliente'),
        ('SOPORTE', 'Soporte'),
    ]

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    mensaje = models.TextField()
    autor_tipo = models.CharField(max_length=10, choices=AUTOR_TIPO_CHOICES)
    creado_en = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if len(self.mensaje) < 5:
            raise ValidationError({'mensaje': 'El mensaje debe tener al menos 5 caracteres.'})
        
        if not self.mensaje.strip():
             raise ValidationError({'mensaje': 'El mensaje no puede estar vacío.'})

    def __str__(self):
        return f"{self.autor_tipo} en {self.ticket.codigo} ({self.creado_en})"
