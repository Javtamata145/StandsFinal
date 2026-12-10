# LINK VIDEO

LINK CANVA: https://canva.link/bd9rg4hh4peeeps

# 🏪 Sistema de Stands (Django)

Aplicación web para gestionar la renta de stands de una feria: los usuarios (editoriales) se registran, reservan stands disponibles, pagan (completo o en partes) y reciben notificaciones. También maneja **preventa**: un administrador puede apartar un stand para un usuario específico, que lo compra con un token.

Proyecto migrado de Java a **Python + Django**.

---

## ⚙️ Tecnologías

- Python 3
- Django 6
- SQLite (base de datos)
- Bootstrap 5 (estilos)

---

## 📁 Estructura del proyecto

```
StandsDjango/
├── config/              # Configuración general del proyecto
│   ├── settings.py      # Base de datos, apps instaladas, idioma, zona horaria
│   └── urls.py          # Mapa general de URLs
├── stands/              # App principal
│   ├── models.py        # Tablas (Usuario, Stand, Reserva, Pago, TransferenciaBloqueados, Notificacion)
│   ├── logica.py        # Reglas del negocio (reservar, pagar, cancelar, tokens…)
│   ├── views.py         # Conectan la lógica con las páginas
│   ├── urls.py          # Rutas de la app
│   ├── admin.py         # Configuración del panel de administrador
│   ├── migrations/      # Historial de cambios de la base de datos
│   └── templates/stands/  # Páginas HTML
├── manage.py
└── requirements.txt
```

### Arquitectura

```
Navegador → urls.py → views.py → logica.py → models.py → Base de datos
                          ↓
                    templates (HTML)
```

- **models.py**: define qué datos existen.
- **logica.py**: define qué se puede hacer con esos datos y valida las reglas.
- **views.py**: recibe las peticiones del navegador, llama a la lógica y muestra el resultado.
- **templates**: lo que ve el usuario.

---

## 🚀 Instalación y ejecución

### 1. Clonar el repositorio
```bash
git clone <URL_DEL_REPOSITORIO>
cd StandsDjango
```

### 2. Crear y activar el entorno virtual

**Linux / Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Crear la base de datos
```bash
python manage.py migrate
```

### 5. Crear un administrador
```bash
python manage.py createsuperuser
```

### 6. Correr el servidor
```bash
python manage.py runserver
```

Abrir en el navegador:
- Sitio: http://127.0.0.1:8000
- Panel de administrador: http://127.0.0.1:8000/admin

---

## 🗃️ Modelos

| Modelo | Descripción |
|---|---|
| **Usuario** | Editorial registrada (nombre, correo, contraseña hasheada, teléfono) |
| **Stand** | Espacio rentable (número, medidas, precio, estado) |
| **Reserva** | Un usuario aparta un stand; tiene fecha límite de pago y monto pagado |
| **Pago** | Pago (parcial o total) asociado a una reserva |
| **TransferenciaBloqueados** | Preventa: stand bloqueado para un usuario con un token de compra |
| **Notificacion** | Mensajes que el sistema envía al usuario |

**Estados de un stand:** Disponible, Reservado, Ocupado, Bloqueado
**Estados de una reserva:** Pendiente, Confirmada, Cancelada, Vencida

---

## 🔄 Funcionalidades

### Usuario
- Registro e inicio de sesión (contraseñas guardadas con hash).
- Ver stands disponibles.
- Reservar un stand (tiene 7 días para pagar).
- Pagar en una o varias partes. Al completar el pago, la reserva se confirma y el stand queda ocupado.
- Cancelar una reserva pendiente (el stand vuelve a estar disponible).
- Usar un token de preventa para comprar un stand bloqueado para él.
- Ver sus notificaciones.

### Administrador (`/admin`)
- Gestionar todos los registros.
- **Preventa:** en *Transferencia bloqueados → Agregar*, elegir un usuario y un stand. El sistema bloquea el stand, genera un token y se lo envía al usuario como notificación.

### Automático
- Las reservas que no se pagan antes de su fecha límite se marcan como **vencidas** y el stand se libera.

---

## 🔑 Flujo de preventa (token)

1. El administrador bloquea un stand para un usuario.
2. El stand deja de aparecer como disponible.
3. El usuario recibe una notificación con su token.
4. El usuario entra a **🔑 Token** e ingresa el código.
5. Si el token es válido y le pertenece, se crea su reserva y paga normalmente.

---

## 📝 Notas

- Hay **dos tipos de usuario**: el `User` de Django (solo para entrar a `/admin`) y el modelo `Usuario` (para usar el sitio). Son independientes.
- `DEBUG = True` está activado para desarrollo. No usar así en producción.
- La carpeta `venv/` y `db.sqlite3` no se suben al repositorio (ver `.gitignore`).