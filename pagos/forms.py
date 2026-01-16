from django import forms
from django.core.validators import RegexValidator
import datetime

class TarjetaForm(forms.Form):
    numero_tarjeta = forms.CharField(
        max_length=16, 
        min_length=16, 
        help_text="Ingrese los 16 dígitos sin espacios",
        validators=[RegexValidator(r'^\d+$', 'Solo se permiten números.')]
    )
    titular = forms.CharField()
    monto = forms.DecimalField(min_value=0.01, max_digits=10, decimal_places=2)
    fecha_vencimiento = forms.CharField(
        help_text="MM/YY",
        validators=[RegexValidator(r'^\d{2}/\d{2}$', 'Formato inválido. Use MM/YY (ej: 12/26)')]
    )
    cvv = forms.CharField(
        max_length=4, 
        min_length=3,
        validators=[RegexValidator(r'^\d+$', 'Solo se permiten números.')]
    )

    def clean_fecha_vencimiento(self):
        fecha_str = self.cleaned_data['fecha_vencimiento']
        try:
            mes, anio = map(int, fecha_str.split('/'))
            anio += 2000
            
            ultimo_dia_mes = 31 
            if mes in [4, 6, 9, 11]: ultimo_dia_mes = 30
            elif mes == 2: ultimo_dia_mes = 29 
            
            vencimiento = datetime.date(anio, mes, ultimo_dia_mes)
            hoy = datetime.date.today()
            
            if vencimiento < hoy:
                raise forms.ValidationError("La tarjeta ha vencido")
            if not (1 <= mes <= 12):
                 raise forms.ValidationError("Mes inválido")
                 
            return fecha_str
        except ValueError:
             raise forms.ValidationError("Fecha inválida")

