from django.db import models
class Estudiante(models.Model):
    nombre = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

