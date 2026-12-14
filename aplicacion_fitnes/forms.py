from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.hashers import make_password

from . import models as no

FECHA_FORMATO = '%Y-%m-%d'
FECHA_HORA_FORMATO = '%Y-%m-%dT%H:%M'
SELECCIONE = '-- Selecciona una opción --'


def _texto(placeholder):
    return forms.TextInput(attrs={'class': 'form-control', 'placeholder': placeholder, 'type': 'text'})


def _numero(**extra):
    attrs = {'class': 'form-control', 'type': 'number'}
    attrs.update(extra)
    return forms.NumberInput(attrs=attrs)


def _select():
    return forms.Select(attrs={'class': 'form-select'})


def _check():
    return forms.CheckboxInput(attrs={'class': 'form-check-input'})


def _fecha():
    return forms.DateInput(format=FECHA_FORMATO, attrs={'class': 'form-control', 'type': 'date'})


# Los modelos no tienen __str__, por eso se define como se muestra cada opcion en los <select>.
def _etiqueta_usuario(obj):
    return f'{obj.nombre} ({obj.email})'


def _etiqueta_entrenador(obj):
    return f'{obj.usuario.nombre} - {obj.especialidad or "Sin especialidad"}'


def _etiqueta_pais(obj):
    return obj.nombre


def _etiqueta_rutina(obj):
    return f'{obj.nombre} ({obj.atleta.nombre})'


class UsuarioForm(forms.ModelForm):
    class Meta:
        model = no.Usuario
        fields = ['nombre', 'email', 'password', 'pais', 'edad', 'peso', 'activo']
        widgets = {
            'nombre': _texto('Nombre completo...'),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico...', 'type': 'email'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña...'}),
            'pais': _select(),
            'edad': _numero(min=0, max=120),
            'peso': _numero(step='0.1', min=0),
            'activo': _check(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pais'].empty_label = SELECCIONE
        self.fields['pais'].label_from_instance = _etiqueta_pais

    def save(self, commit=True):
        # La contraseña nunca se guarda en texto plano.
        usuario = super().save(commit=False)
        usuario.password = make_password(self.cleaned_data['password'])
        if commit:
            usuario.save()
        return usuario


class EntrenadorForm(forms.ModelForm):
    class Meta:
        model = no.Entrenador
        fields = ['usuario', 'especialidad', 'certificaciones', 'anios_experiencia']
        widgets = {
            'usuario': _select(),
            'especialidad': _texto('Especialidad...'),
            'certificaciones': _texto('Certificaciones...'),
            'anios_experiencia': _numero(min=0),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['usuario'].empty_label = SELECCIONE
        self.fields['usuario'].label_from_instance = _etiqueta_usuario


class EjercicioForm(forms.ModelForm):
    class Meta:
        model = no.Ejercicio
        fields = ['nombre', 'grupo_muscular', 'equipamiento', 'activo']
        widgets = {
            'nombre': _texto('Nombre del ejercicio...'),
            'grupo_muscular': _select(),
            'equipamiento': _select(),
            'activo': _check(),
        }


class RutinaForm(forms.ModelForm):
    class Meta:
        model = no.Rutina
        fields = ['nombre', 'entrenador', 'atleta', 'estado', 'fecha_inicio', 'fecha_fin']
        widgets = {
            'nombre': _texto('Nombre de la rutina...'),
            'entrenador': _select(),
            'atleta': _select(),
            'estado': _select(),
            'fecha_inicio': _fecha(),
            'fecha_fin': _fecha(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['entrenador'].empty_label = SELECCIONE
        self.fields['atleta'].empty_label = SELECCIONE
        self.fields['entrenador'].label_from_instance = _etiqueta_entrenador
        self.fields['atleta'].label_from_instance = _etiqueta_usuario

    def clean(self):
        datos = super().clean()
        inicio = datos.get('fecha_inicio')
        fin = datos.get('fecha_fin')
        if inicio and fin and fin < inicio:
            self.add_error('fecha_fin', 'La fecha de término no puede ser anterior a la fecha de inicio.')
        return datos


class ProgresoForm(forms.ModelForm):
    class Meta:
        model = no.Progreso
        fields = ['atleta', 'rutina', 'fecha', 'peso_corporal_kg', 'estado']
        widgets = {
            'atleta': _select(),
            'rutina': _select(),
            'fecha': forms.DateTimeInput(format=FECHA_HORA_FORMATO, attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'peso_corporal_kg': _numero(step='0.1', min=0),
            'estado': _select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['atleta'].empty_label = SELECCIONE
        self.fields['rutina'].empty_label = SELECCIONE
        self.fields['atleta'].label_from_instance = _etiqueta_usuario
        self.fields['rutina'].label_from_instance = _etiqueta_rutina
        self.fields['fecha'].input_formats = [FECHA_HORA_FORMATO, '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']


class MetodoPagoForm(forms.ModelForm):
    class Meta:
        model = no.MetodoPago
        fields = ['usuario', 'tipo', 'proveedor', 'ultimos_digitos', 'predeterminado', 'activo']
        widgets = {
            'usuario': _select(),
            'tipo': _select(),
            'proveedor': _texto('Proveedor (Visa, Mastercard, PayPal...)'),
            'ultimos_digitos': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234', 'maxlength': 4}),
            'predeterminado': _check(),
            'activo': _check(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['usuario'].empty_label = SELECCIONE
        self.fields['usuario'].label_from_instance = _etiqueta_usuario


# Formularios solo para habilitar / deshabilitar (eliminado lógico). Usan el campo
# booleano 'activo' que ya existe en el modelo, por eso no hace falta una migración nueva.
class CambiarEstadoEjercicioForm(forms.ModelForm):
    class Meta:
        model = no.Ejercicio
        fields = ['activo']


class CambiarEstadoUsuarioForm(forms.ModelForm):
    class Meta:
        model = no.Usuario
        fields = ['activo']


# ---------- Grupos y permisos (README paso 22) ----------
ACCIONES_PERMISO = {'add': 'Agregar', 'view': 'Ver', 'change': 'Modificar', 'delete': 'Eliminar'}


NOMBRES_MODELO = {
    'pais': 'País', 'region': 'Región', 'provincia': 'Provincia', 'comuna': 'Comuna',
    'usuario': 'Usuario (atleta)', 'entrenador': 'Entrenador', 'ejercicio': 'Ejercicio',
    'rutina': 'Rutina', 'rutinaejercicio': 'Ejercicio de rutina', 'progreso': 'Progreso',
    'progresoejercicio': 'Ejercicio de progreso', 'auditoria': 'Auditoría',
    'metodopago': 'Método de pago', 'group': 'Grupos y permisos',
}
ORDEN_ACCIONES = ['view', 'add', 'change', 'delete']


def _etiqueta_permiso(permiso):
    accion = permiso.codename.split('_', 1)[0]
    return f'{ACCIONES_PERMISO.get(accion, accion)} {permiso.content_type.model}'


class FormularioGrupo(forms.ModelForm):
    # Solo se ofrecen los permisos de FitApp y los de grupos (app "auth").
    permissions = forms.ModelMultipleChoiceField(
        label='Permisos',
        queryset=Permission.objects.filter(
            content_type__app_label__in=['aplicacion_fitnes', 'auth'],
            content_type__model__in=[
                'pais', 'region', 'provincia', 'comuna', 'usuario', 'entrenador', 'ejercicio',
                'rutina', 'rutinaejercicio', 'progreso', 'progresoejercicio', 'auditoria',
                'metodopago', 'group',
            ],
        ).select_related('content_type').order_by('content_type__model', 'codename'),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    # Los usuarios que inician sesion son los de django.contrib.auth (no el modelo Usuario de FitApp).
    usuarios = forms.ModelMultipleChoiceField(
        label='Usuarios',
        queryset=get_user_model().objects.all().order_by('username'),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre del grupo'}
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del grupo...', 'type': 'text'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['permissions'].label_from_instance = _etiqueta_permiso
        self.fields['usuarios'].label_from_instance = lambda u: u.get_username()
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    def save(self, commit=True):
        grupo = super().save(commit=commit)
        if commit:
            grupo.user_set.set(self.cleaned_data['usuarios'])
        return grupo

    def permisos_agrupados(self):
        """Permisos agrupados por entidad, para mostrarlos como lista desplegable."""
        seleccionados = {str(v) for v in (self['permissions'].value() or [])}
        grupos = {}
        for permiso in self.fields['permissions'].queryset:
            accion = permiso.codename.split('_', 1)[0]
            grupos.setdefault(permiso.content_type.model, []).append({
                'id': permiso.pk,
                'accion': accion,
                'etiqueta': ACCIONES_PERMISO.get(accion, accion),
                'marcado': str(permiso.pk) in seleccionados,
            })
        resultado = []
        for modelo, lista in grupos.items():
            lista.sort(key=lambda x: ORDEN_ACCIONES.index(x['accion']) if x['accion'] in ORDEN_ACCIONES else 99)
            resultado.append({
                'modelo': NOMBRES_MODELO.get(modelo, modelo),
                'permisos': lista,
                'marcados': sum(1 for x in lista if x['marcado']),
            })
        return sorted(resultado, key=lambda g: g['modelo'])
