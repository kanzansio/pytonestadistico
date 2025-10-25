# Estructura del Proyecto

```
competencias_app/
├── src/
│   ├── main.py                 # Aplicación principal Flask
│   ├── models/
│   │   ├── evaluacion.py       # Modelo de Evaluación
│   │   └── usuario.py          # Modelos de Usuario y Empresa
│   ├── routes/
│   │   ├── auth.py             # Rutas de autenticación
│   │   └── evaluacion.py       # Rutas de evaluaciones
│   ├── database/
│   │   └── app.db              # Base de datos SQLite (generada)
│   └── static/                 # Frontend compilado (React)
│       ├── index.html
│       └── assets/
├── venv/                       # Entorno virtual Python (no incluir en Git)
├── init_db.py                  # Script de inicialización de BD
├── requirements.txt            # Dependencias Python
├── .env.example                # Plantilla de variables de entorno
├── .gitignore                  # Archivos a ignorar en Git
├── README.md                   # Documentación completa
├── INICIO_RAPIDO.md            # Guía de inicio rápido
└── ESTRUCTURA.md               # Este archivo
```

## Descripción de Archivos Clave

### **Backend (Python/Flask)**

#### `src/main.py`
- Aplicación principal Flask
- Configuración de la base de datos
- Registro de blueprints (rutas)
- Servir el frontend estático

#### `src/models/evaluacion.py`
- Modelo de datos para evaluaciones
- Campos: vendedor, líder, competencias, empresa, usuario
- Métodos: to_dict(), from_dict()

#### `src/models/usuario.py`
- Modelo de Empresa (nombre, código)
- Modelo de Usuario (email, password, rol, empresa)
- Métodos de autenticación: set_password(), check_password()

#### `src/routes/auth.py`
- POST /api/auth/registro-empresa
- POST /api/auth/login
- POST /api/auth/logout
- GET /api/auth/me
- POST /api/auth/registro-usuario (admin)
- GET /api/auth/usuarios (admin)
- Decoradores: @login_required, @admin_required

#### `src/routes/evaluacion.py`
- GET /api/competencias
- GET /api/evaluaciones
- POST /api/evaluaciones
- GET /api/evaluaciones/:id/dashboard
- GET /api/evaluaciones/:id/plan-accion
- Datos de las 17 competencias con recursos de coaching

### **Frontend (React)**

El frontend está en el proyecto `competencias-web/` y se compila a `src/static/`

Componentes principales:
- `App.jsx` - Aplicación principal con tabs
- `Login.jsx` - Pantalla de inicio de sesión
- `Registro.jsx` - Pantalla de registro de empresa

### **Base de Datos**

#### Tablas:
1. **empresas**
   - id, nombre, codigo, created_at

2. **usuarios**
   - id, email, password_hash, nombre, rol, empresa_id, activo, created_at, last_login

3. **evaluaciones**
   - id, nombre_vendedor, nombre_lider, fecha_evaluacion, competencias_data (JSON), empresa_id, usuario_id, created_at, updated_at

## Flujo de Datos

### Registro de Empresa
```
Frontend (Registro.jsx) 
  → POST /api/auth/registro-empresa 
  → auth.py (registro_empresa) 
  → Crea Empresa + Usuario Admin en BD 
  → Retorna confirmación
```

### Login
```
Frontend (Login.jsx) 
  → POST /api/auth/login 
  → auth.py (login) 
  → Verifica credenciales 
  → Crea sesión (cookie) 
  → Retorna datos de usuario
```

### Crear Evaluación
```
Frontend (App.jsx - Tab Nueva Evaluación) 
  → POST /api/evaluaciones 
  → evaluacion.py (create_evaluacion) 
  → Guarda en BD con empresa_id y usuario_id de la sesión 
  → Retorna evaluación creada
```

### Ver Dashboard
```
Frontend (App.jsx - Tab Dashboard) 
  → GET /api/evaluaciones/:id/dashboard 
  → evaluacion.py (get_dashboard_data) 
  → Calcula brechas y prepara datos para gráficos 
  → Retorna datos formateados
```

### Generar Plan de Acción
```
Frontend (App.jsx - Tab Plan de Acción) 
  → GET /api/evaluaciones/:id/plan-accion 
  → evaluacion.py (get_plan_accion) 
  → Filtra competencias con brecha ≥ 2 
  → Busca recursos de coaching correspondientes 
  → Retorna plan de acción automatizado
```

## Seguridad

### Autenticación
- Contraseñas hasheadas con Werkzeug (PBKDF2)
- Sesiones con cookies HTTP-only
- Decoradores @login_required y @admin_required

### Privacidad
- Cada query filtra por empresa_id de la sesión
- No hay acceso cruzado entre empresas
- Los usuarios solo ven datos de su empresa

## Extensibilidad

### Agregar una nueva competencia
Editar `src/routes/evaluacion.py` → `COMPETENCIAS_DATA`

### Agregar un nuevo rol
Editar `src/models/usuario.py` → campo `rol`

### Agregar un nuevo endpoint
Crear nueva función en `src/routes/evaluacion.py` o `src/routes/auth.py`

### Cambiar el frontend
Editar archivos en `competencias-web/src/`, compilar con `pnpm run build`, copiar a `src/static/`
