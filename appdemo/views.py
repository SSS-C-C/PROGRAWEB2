from django.shortcuts import render

def home(request):
    return render(request, 'appdemo/home.html')
def contacto(request):
    return render(request, 'appdemo/contacto.html')
def base(request):
    return render(request, 'appdemo/base.html')
