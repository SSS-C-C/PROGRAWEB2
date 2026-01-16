from django.shortcuts import render, redirect, get_object_or_404
from .forms import TarjetaForm
from .models import Pago

def pago(request):
    f = TarjetaForm(request.POST or None)
    if f.is_valid():
        # Guardar el pago
        datos = f.cleaned_data
        nuevo_pago = Pago.objects.create(
            titular=datos['titular'],
            ultimos_digitos=datos['numero_tarjeta'][-4:],
            monto=datos['monto']
        )
        return redirect('exito', pago_id=nuevo_pago.id)
    return render(request, 'pago.html', {'form': f})

def exito(request, pago_id):
    pago_obj = get_object_or_404(Pago, id=pago_id)
    return render(request, 'exito.html', {'pago': pago_obj})
