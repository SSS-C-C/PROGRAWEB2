from django.db import models

# Create your models here.

class Pago(models.Model):
    titular = models.CharField(max_length=100)
    ultimos_digitos = models.CharField(max_length=4)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titular} - ${self.monto} - {self.fecha.strftime('%Y-%m-%d %H:%M')}"
