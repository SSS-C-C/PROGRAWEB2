from django import forms
from .models import Ticket, InteraccionTicket, CategoriaTicket, Cliente

class FormTicket(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['cliente', 'categoria', 'titulo', 'descripcion']

    def __init__(self, *args, **kwargs):
        super(FormTicket, self).__init__(*args, **kwargs)
        
        self.fields['categoria'].queryset = CategoriaTicket.objects.filter(activa=True)
       
        self.fields['cliente'].queryset = Cliente.objects.filter(activo=True)
    
    def clean_cliente(self):
        cliente = self.cleaned_data.get('cliente')
        if cliente and not cliente.activo:
             raise forms.ValidationError("El cliente seleccionado no está activo y no puede crear tickets.")
        return cliente

class FormAsignacion(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['asignado_a', 'estado']

    def clean(self):
        cleaned_data = super().clean()
        estado = cleaned_data.get('estado')
        asignado_a = cleaned_data.get('asignado_a')
        
        
        if self.instance.prioridad == 'CRITICA' and not asignado_a:
            self.add_error('asignado_a', 'Tickets críticos requieren asignación.')
        
        return cleaned_data

class FormInteraccionTicket(forms.ModelForm):

    nuevo_estado = forms.ChoiceField(
        choices=[
            ('ABIERTO', 'Permanecer Abierto'),
            ('EN_PROCESO', 'Pasar a En Proceso'),
            ('CERRADO', 'Cerrar Ticket'),
        ],
        required=False,
        label="Nuevo Estado",
        initial='EN_PROCESO'
    )

    class Meta:
        model = InteraccionTicket
        fields = ['mensaje'] 

    def save(self, commit=True):
        interaccion = super().save(commit=False)
        if commit:
            interaccion.save()
        return interaccion
