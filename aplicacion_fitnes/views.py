from django.shortcuts import render
from rest_framework import viewsets
from django.views.generic import ListView

from . import models as no
from . import serializer as ser

from .models import Pais
from .models import Provincia
from .models import Region
from .models import Comuna
from django.shortcuts import render
from rest_framework import viewsets

from .models import Pais
from .models import Provincia
from .models import Usuario
from .models import Entrenador
from .models import Ejercicio
from .models import Rutina
from .models import RutinaEjercicio
from .models import Progreso
from .models import ProgresoEjercicio
from .models import Auditoria
from .models import MetodoPago
from .models import Region
from .models import Comuna

from .serializer import PaisSerializer
from .serializer import RegionSerializer
from .serializer import ProvinciaSerializer
from .serializer import ComunaSerializer

# Create your views here.

def inicio(request):
    return render(request, 'aplicacion_fitnes/inicio.html')

def error_404(request):
    return render(request, '404.html', status=404)

class PaisViewSet(viewsets.ModelViewSet):
    queryset = no.Pais.objects.all()
    serializer_class = ser.PaisSerializer

class RegionViewSet(viewsets.ModelViewSet):
    queryset = no.Region.objects.all()
    serializer_class = ser.RegionSerializer

class RegionListView(ListView):
    model = no.Region
    template_name = 'aplicacion_fitnes/regiones/lista_regiones.html'

class ProvinciaViewSet(viewsets.ModelViewSet):
    queryset = no.Provincia.objects.all()
    serializer_class = ser.ProvinciaSerializer

class ComunaViewSet(viewsets.ModelViewSet):
    queryset = no.Comuna.objects.all()
    serializer_class = ser.ComunaSerializer
    


# =====================================================================
# VISTAS AGREGADAS (se mantienen intactas las vistas de arriba)
# =====================================================================
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect
from django.views.generic import CreateView, UpdateView, DetailView, DeleteView

from . import forms as fo


def registrar_auditoria(request, entidad, entidad_id, accion, anterior=None, nuevo=None):
    """Guarda un registro en Auditoria. El usuario autenticado es un User de Django,
    por eso su nombre va en 'detalle' (el FK de Auditoria apunta al modelo Usuario)."""
    no.Auditoria.objects.create(
        entidad=entidad,
        entidad_id=entidad_id,
        accion=accion,
        estado_anterior=anterior,
        estado_nuevo=nuevo,
        detalle=f'Realizado por: {request.user.get_username()}'[:255],
    )


# ---------- ViewSets (API REST) de los modelos que faltaban ----------
class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = no.Usuario.objects.all()
    serializer_class = ser.UsuarioSerializer

class EntrenadorViewSet(viewsets.ModelViewSet):
    queryset = no.Entrenador.objects.all()
    serializer_class = ser.EntrenadorSerializer

class EjercicioViewSet(viewsets.ModelViewSet):
    queryset = no.Ejercicio.objects.all()
    serializer_class = ser.EjercicioSerializer

class RutinaViewSet(viewsets.ModelViewSet):
    queryset = no.Rutina.objects.all()
    serializer_class = ser.RutinaSerializer

class RutinaEjercicioViewSet(viewsets.ModelViewSet):
    queryset = no.RutinaEjercicio.objects.all()
    serializer_class = ser.RutinaEjercicioSerializer

class ProgresoViewSet(viewsets.ModelViewSet):
    queryset = no.Progreso.objects.all()
    serializer_class = ser.ProgresoSerializer

class ProgresoEjercicioViewSet(viewsets.ModelViewSet):
    queryset = no.ProgresoEjercicio.objects.all()
    serializer_class = ser.ProgresoEjercicioSerializer

class AuditoriaViewSet(viewsets.ModelViewSet):
    queryset = no.Auditoria.objects.all()
    serializer_class = ser.AuditoriaSerializer

class MetodoPagoViewSet(viewsets.ModelViewSet):
    queryset = no.MetodoPago.objects.all()
    serializer_class = ser.MetodoPagoSerializer


# ---------- Paises ----------
class PaisListView(ListView):
    model = no.Pais
    template_name = 'aplicacion_fitnes/paises/lista_paises.html'


# ---------- Ejercicios (CRUD completo) ----------
class ListadoEjercicios(ListView):
    model = no.Ejercicio
    template_name = 'aplicacion_fitnes/ejercicios/lista_ejercicios.html'

class CrearEjercicio(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    success_message = 'Ejercicio creado correctamente.'
    model = no.Ejercicio
    form_class = fo.EjercicioForm
    success_url = reverse_lazy('listado_ejercicios')
    template_name = 'aplicacion_fitnes/ejercicios/formulario_ejercicio.html'

class ActualizarEjercicio(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    success_message = 'Ejercicio actualizado correctamente.'
    model = no.Ejercicio
    form_class = fo.EjercicioForm
    success_url = reverse_lazy('listado_ejercicios')
    template_name = 'aplicacion_fitnes/ejercicios/formulario_ejercicio.html'

class DetalleEjercicio(DetailView):
    model = no.Ejercicio
    template_name = 'aplicacion_fitnes/ejercicios/detalle_ejercicio.html'

class EliminarEjercicio(LoginRequiredMixin, DeleteView):
    model = no.Ejercicio
    success_url = reverse_lazy('listado_ejercicios')
    template_name = 'aplicacion_fitnes/ejercicios/eliminar_ejercicio.html'

    def form_valid(self, form):
        messages.success(self.request, f'Ejercicio "{self.object.nombre}" eliminado correctamente.')
        return super().form_valid(form)


# Eliminado lógico: habilita o deshabilita un ejercicio sin borrarlo de la base de datos.
class CambiarEstadoEjercicio(LoginRequiredMixin, UpdateView):
    model = no.Ejercicio
    form_class = fo.CambiarEstadoEjercicioForm
    http_method_names = ['post']

    def form_valid(self, form):
        self.object = form.save()
        estado = 'habilitado' if self.object.activo else 'deshabilitado'
        messages.success(self.request, f'Ejercicio "{self.object.nombre}" {estado}.')
        return redirect('listado_ejercicios')

    def form_invalid(self, form):
        return HttpResponseBadRequest('Estado no válido.')


# ---------- Rutinas (CRUD completo, con registro en Auditoria) ----------
class ListadoRutinas(ListView):
    model = no.Rutina
    queryset = no.Rutina.objects.select_related('entrenador__usuario', 'atleta')
    template_name = 'aplicacion_fitnes/rutinas/lista_rutinas.html'

class CrearRutina(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    success_message = 'Rutina creada correctamente.'
    model = no.Rutina
    form_class = fo.RutinaForm
    success_url = reverse_lazy('listado_rutinas')
    template_name = 'aplicacion_fitnes/rutinas/formulario_rutina.html'

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        registrar_auditoria(self.request, 'Rutina', self.object.pk, 'crear', None, self.object.estado)
        return respuesta

class ActualizarRutina(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    success_message = 'Rutina actualizada correctamente.'
    model = no.Rutina
    form_class = fo.RutinaForm
    success_url = reverse_lazy('listado_rutinas')
    template_name = 'aplicacion_fitnes/rutinas/formulario_rutina.html'

    def form_valid(self, form):
        estado_anterior = form.initial.get('estado')
        respuesta = super().form_valid(form)
        registrar_auditoria(self.request, 'Rutina', self.object.pk, 'actualizar', estado_anterior, self.object.estado)
        return respuesta

class DetalleRutina(DetailView):
    model = no.Rutina
    queryset = no.Rutina.objects.select_related('entrenador__usuario', 'atleta')
    template_name = 'aplicacion_fitnes/rutinas/detalle_rutina.html'

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto['detalle_ejercicios'] = no.RutinaEjercicio.objects.filter(rutina=self.object).select_related('ejercicio')
        return contexto

class EliminarRutina(LoginRequiredMixin, DeleteView):
    model = no.Rutina
    success_url = reverse_lazy('listado_rutinas')
    template_name = 'aplicacion_fitnes/rutinas/eliminar_rutina.html'

    def form_valid(self, form):
        registrar_auditoria(self.request, 'Rutina', self.object.pk, 'eliminar', self.object.estado, None)
        messages.success(self.request, f'Rutina "{self.object.nombre}" eliminada correctamente.')
        return super().form_valid(form)


# ---------- Usuarios (atletas) ----------
class ListadoUsuarios(ListView):
    model = no.Usuario
    queryset = no.Usuario.objects.select_related('pais')
    template_name = 'aplicacion_fitnes/usuarios/lista_usuarios.html'

class CambiarEstadoUsuario(LoginRequiredMixin, UpdateView):
    model = no.Usuario
    form_class = fo.CambiarEstadoUsuarioForm
    http_method_names = ['post']

    def form_valid(self, form):
        self.object = form.save()
        estado = 'habilitado' if self.object.activo else 'deshabilitado'
        messages.success(self.request, f'Usuario "{self.object.nombre}" {estado}.')
        return redirect('listado_usuarios')

    def form_invalid(self, form):
        return HttpResponseBadRequest('Estado no válido.')

class CrearUsuario(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    success_message = 'Usuario creado correctamente.'
    model = no.Usuario
    form_class = fo.UsuarioForm
    success_url = reverse_lazy('listado_usuarios')
    template_name = 'aplicacion_fitnes/usuarios/crear_usuario.html'


# ---------- Entrenadores ----------
class ListadoEntrenadores(ListView):
    model = no.Entrenador
    queryset = no.Entrenador.objects.select_related('usuario')
    template_name = 'aplicacion_fitnes/entrenadores/lista_entrenadores.html'

class CrearEntrenador(LoginRequiredMixin, CreateView):
    model = no.Entrenador
    form_class = fo.EntrenadorForm
    success_url = reverse_lazy('listado_entrenadores')
    template_name = 'aplicacion_fitnes/entrenadores/crear_entrenador.html'


# ---------- Progreso ----------
class ListadoProgresos(ListView):
    model = no.Progreso
    queryset = no.Progreso.objects.select_related('atleta', 'rutina')
    template_name = 'aplicacion_fitnes/progresos/lista_progresos.html'

class CrearProgreso(LoginRequiredMixin, CreateView):
    model = no.Progreso
    form_class = fo.ProgresoForm
    success_url = reverse_lazy('listado_progresos')
    template_name = 'aplicacion_fitnes/progresos/crear_progreso.html'


# ---------- Metodos de pago ----------
class ListadoMetodosPago(ListView):
    model = no.MetodoPago
    queryset = no.MetodoPago.objects.select_related('usuario')
    template_name = 'aplicacion_fitnes/metodos_pago/lista_metodos_pago.html'

class CrearMetodoPago(LoginRequiredMixin, CreateView):
    model = no.MetodoPago
    form_class = fo.MetodoPagoForm
    success_url = reverse_lazy('listado_metodos_pago')
    template_name = 'aplicacion_fitnes/metodos_pago/crear_metodo_pago.html'


# ---------- Auditoria (solo lectura) ----------
class ListadoAuditorias(ListView):
    model = no.Auditoria
    queryset = no.Auditoria.objects.order_by('-fecha')
    template_name = 'aplicacion_fitnes/auditoria/lista_auditorias.html'


# ---------- Registro de nuevos usuarios (README paso 21) ----------
def registro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registro exitoso. ¡Bienvenido!')
            return redirect('/')
        else:
            messages.error(request, 'No ha sido posible registrarlo. Por favor revise el formulario por errores.')
    else:
        form = UserCreationForm()
    for campo in form.fields.values():
        campo.widget.attrs['class'] = 'form-control'
    return render(request, 'registration/registro.html', {'form': form})
