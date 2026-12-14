from django.urls import path, include
from rest_framework import routers
from aplicacion_fitnes import views

enrutador = routers.DefaultRouter()


enrutador.register(r'paises', views.PaisViewSet)
enrutador.register(r'regiones', views.RegionViewSet)
enrutador.register(r'provincias', views.ProvinciaViewSet)
enrutador.register(r'comunas', views.ComunaViewSet)
enrutador.register(r'usuarios', views.UsuarioViewSet)
enrutador.register(r'entrenadores', views.EntrenadorViewSet)
enrutador.register(r'ejercicios', views.EjercicioViewSet)
enrutador.register(r'rutinas', views.RutinaViewSet)
enrutador.register(r'rutinas_ejercicios', views.RutinaEjercicioViewSet)
enrutador.register(r'progresos', views.ProgresoViewSet)
enrutador.register(r'progresos_ejercicios', views.ProgresoEjercicioViewSet)
enrutador.register(r'auditorias', views.AuditoriaViewSet)
enrutador.register(r'metodos_pago', views.MetodoPagoViewSet)

urlpatterns = [
    path('', include(enrutador.urls)),
    path('regiones/listado_regiones', views.RegionListView.as_view(), name='listado_regiones'),

    path('paises/listado_paises', views.PaisListView.as_view(), name='listado_paises'),

    path('ejercicios/listado_ejercicios', views.ListadoEjercicios.as_view(), name='listado_ejercicios'),
    path('ejercicios/crear_ejercicio', views.CrearEjercicio.as_view(), name='crear_ejercicio'),
    path('ejercicios/<int:pk>/actualizar_ejercicio', views.ActualizarEjercicio.as_view(), name='actualizar_ejercicio'),
    path('ejercicios/<int:pk>/detalle_ejercicio', views.DetalleEjercicio.as_view(), name='detalle_ejercicio'),
    path('ejercicios/<int:pk>/eliminar_ejercicio', views.EliminarEjercicio.as_view(), name='eliminar_ejercicio'),
    path('ejercicios/<int:pk>/cambiar_estado', views.CambiarEstadoEjercicio.as_view(), name='cambiar_estado_ejercicio'),

    path('rutinas/listado_rutinas', views.ListadoRutinas.as_view(), name='listado_rutinas'),
    path('rutinas/crear_rutina', views.CrearRutina.as_view(), name='crear_rutina'),
    path('rutinas/<int:pk>/actualizar_rutina', views.ActualizarRutina.as_view(), name='actualizar_rutina'),
    path('rutinas/<int:pk>/detalle_rutina', views.DetalleRutina.as_view(), name='detalle_rutina'),
    path('rutinas/<int:pk>/eliminar_rutina', views.EliminarRutina.as_view(), name='eliminar_rutina'),

    path('usuarios/listado_usuarios', views.ListadoUsuarios.as_view(), name='listado_usuarios'),
    path('usuarios/crear_usuario', views.CrearUsuario.as_view(), name='crear_usuario'),
    path('usuarios/<int:pk>/cambiar_estado', views.CambiarEstadoUsuario.as_view(), name='cambiar_estado_usuario'),

    path('entrenadores/listado_entrenadores', views.ListadoEntrenadores.as_view(), name='listado_entrenadores'),
    path('entrenadores/crear_entrenador', views.CrearEntrenador.as_view(), name='crear_entrenador'),

    path('progresos/listado_progresos', views.ListadoProgresos.as_view(), name='listado_progresos'),
    path('progresos/crear_progreso', views.CrearProgreso.as_view(), name='crear_progreso'),

    path('metodos_pago/listado_metodos_pago', views.ListadoMetodosPago.as_view(), name='listado_metodos_pago'),
    path('metodos_pago/crear_metodo_pago', views.CrearMetodoPago.as_view(), name='crear_metodo_pago'),

    path('auditoria/listado_auditorias', views.ListadoAuditorias.as_view(), name='listado_auditorias'),

    path('grupos/listado_grupos', views.ListadoGrupos.as_view(), name='listado_grupos'),
    path('grupos/crear_grupo', views.CrearGrupo.as_view(), name='crear_grupo'),
    path('grupos/<int:pk>/actualizar_grupo', views.ActualizarGrupo.as_view(), name='actualizar_grupo'),
    path('grupos/<int:pk>/eliminar_grupo', views.EliminarGrupo.as_view(), name='eliminar_grupo'),
]
