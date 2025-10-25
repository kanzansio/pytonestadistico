# Sistema de Evaluación de Competencias Comerciales

## 📋 Descripción

Sistema web completo para evaluar competencias comerciales con autenticación por empresa y usuario. Permite a líderes y mentores comerciales evaluar a sus vendedores, identificar brechas de desarrollo y generar planes de acción automatizados.

---

## ✨ Características Principales

### **Autenticación y Seguridad**
- ✅ Sistema de registro de empresas
- ✅ Autenticación por email y contraseña
- ✅ Roles de usuario (Admin y Usuario regular)
- ✅ Sesiones seguras con cookies HTTP-only
- ✅ Privacidad total: cada empresa solo ve sus propios datos

### **Gestión de Evaluaciones**
- ✅ 17 competencias organizadas en 4 categorías (Mentalidad, Conocimiento, Habilidad, Disciplina)
- ✅ Evaluación dual (vendedor + líder)
- ✅ Cálculo automático de brechas
- ✅ Formato condicional por colores (rojo/amarillo/verde)

### **Visualización de Datos**
- ✅ Dashboard con gráficos interactivos (barras y radar)
- ✅ Análisis visual de brechas por competencia
- ✅ Comparación de perfil deseado vs. real

### **Plan de Acción Automatizado**
- ✅ Generación automática basada en brechas ≥ 2
- ✅ Acciones sugeridas específicas por competencia
- ✅ Preguntas de coaching poderosas
- ✅ Ejercicios de mentoría paso a paso
- ✅ Priorización automática (ALTA/MEDIA)

### **Historial y Seguimiento**
- ✅ Almacenamiento de todas las evaluaciones
- ✅ Comparación de progreso en el tiempo
- ✅ Filtrado automático por empresa

---

## 🛠️ Tecnologías Utilizadas

### **Backend**
- Python 3.11
- Flask (Framework web)
- SQLAlchemy (ORM)
- SQLite (Base de datos)
- Werkzeug (Seguridad y hashing de contraseñas)

### **Frontend**
- React 18
- Vite (Build tool)
- TailwindCSS (Estilos)
- shadcn/ui (Componentes UI)
- Recharts (Gráficos)
- Lucide Icons (Iconografía)

---

## 📦 Instalación

### **Requisitos Previos**
- Python 3.11 o superior
- Node.js 18 o superior
- pnpm (gestor de paquetes)

### **Paso 1: Clonar o descargar el proyecto**
```bash
# Si tienes el proyecto en un repositorio
git clone <url-del-repositorio>
cd competencias_app

# Si descargaste el ZIP
unzip competencias_app.zip
cd competencias_app
```

### **Paso 2: Configurar el Backend (Flask)**

```bash
# Crear entorno virtual de Python
python3.11 -m venv venv

# Activar entorno virtual
# En Linux/Mac:
source venv/bin/activate
# En Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Inicializar la base de datos
python init_db.py
```

Deberías ver:
```
✓ Tablas antiguas eliminadas
✓ Tablas nuevas creadas:
  - empresas
  - usuarios
  - evaluaciones
✅ Base de datos inicializada exitosamente
```

### **Paso 3: Configurar Variables de Entorno (Opcional pero Recomendado)**

Crea un archivo `.env` en la raíz del proyecto:

```bash
# .env
SECRET_KEY=tu-clave-secreta-super-segura-cambiar-en-produccion
```

### **Paso 4: Iniciar el Servidor**

```bash
# Asegúrate de que el entorno virtual esté activado
source venv/bin/activate

# Iniciar el servidor Flask
python src/main.py
```

El servidor estará disponible en: **http://localhost:5000**

---

## 🚀 Uso de la Aplicación

### **1. Primer Uso: Registrar tu Empresa**

1. Abre el navegador en `http://localhost:5000`
2. Haz clic en **"Registrar Empresa"**
3. Completa el formulario:
   - **Nombre de la Empresa:** Ej: "ACME Corp"
   - **Código de Empresa:** Ej: "ACME2025" (debe ser único)
   - **Nombre del Administrador:** Ej: "Juan Pérez"
   - **Email:** Ej: "admin@acme.com"
   - **Contraseña:** Mínimo 6 caracteres
4. Haz clic en **"Registrar Empresa"**

### **2. Iniciar Sesión**

1. Ingresa el email y contraseña del administrador
2. Haz clic en **"Iniciar Sesión"**

### **3. Crear una Evaluación**

1. En la pestaña **"Nueva Evaluación"**:
   - Ingresa el nombre del vendedor
   - Ingresa el nombre del líder
   - Completa la evaluación para cada competencia:
     - **Nivel Real (Vendedor):** Autoevaluación del vendedor (1-10)
     - **Nivel Real (Líder):** Evaluación del líder (1-10)
   - La **Brecha** se calcula automáticamente
2. Haz clic en **"Guardar Evaluación"**

### **4. Ver Dashboard**

Después de guardar, automáticamente verás:
- **Gráfico de Barras:** Brechas por competencia
- **Gráfico de Radar:** Perfil deseado vs. real

### **5. Revisar Plan de Acción**

En la pestaña **"Plan de Acción"** encontrarás:
- Solo las competencias con brecha ≥ 2
- Para cada competencia:
  - **Acciones Sugeridas** (columna azul)
  - **Preguntas de Coaching** (columna verde)
  - **Ejercicios de Mentoría** (columna morada)

### **6. Consultar Historial**

En la pestaña **"Historial"**:
- Ver todas las evaluaciones guardadas
- Hacer clic en **"Ver Detalles"** para revisar una evaluación anterior

---

## 👥 Gestión de Usuarios (Solo Administradores)

### **Crear Nuevos Usuarios**

Los administradores pueden crear usuarios adicionales usando la API:

```bash
# Endpoint: POST /api/auth/registro-usuario
# Headers: Cookie de sesión del admin

curl -X POST http://localhost:5000/api/auth/registro-usuario \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "nombre": "María García",
    "email": "maria@acme.com",
    "password": "password123",
    "rol": "usuario"
  }'
```

**Nota:** Para uso en producción, se recomienda crear una interfaz de administración en el frontend.

---

## 🗄️ Estructura de la Base de Datos

### **Tabla: empresas**
- `id` (PK)
- `nombre` (Nombre de la empresa)
- `codigo` (Código único de empresa)
- `created_at` (Fecha de creación)

### **Tabla: usuarios**
- `id` (PK)
- `email` (Email único)
- `password_hash` (Contraseña hasheada)
- `nombre` (Nombre completo)
- `rol` ('admin' o 'usuario')
- `empresa_id` (FK → empresas)
- `activo` (Boolean)
- `created_at` (Fecha de creación)
- `last_login` (Último inicio de sesión)

### **Tabla: evaluaciones**
- `id` (PK)
- `nombre_vendedor` (Nombre del vendedor evaluado)
- `nombre_lider` (Nombre del líder evaluador)
- `fecha_evaluacion` (Fecha de la evaluación)
- `competencias_data` (JSON con las 17 competencias)
- `empresa_id` (FK → empresas)
- `usuario_id` (FK → usuarios)
- `created_at` (Fecha de creación)
- `updated_at` (Última actualización)

---

## 🔐 Seguridad

### **Contraseñas**
- Las contraseñas se hashean usando `werkzeug.security.generate_password_hash`
- Nunca se almacenan en texto plano

### **Sesiones**
- Cookies HTTP-only (no accesibles desde JavaScript)
- SameSite=Lax (protección contra CSRF)
- Duración: 24 horas

### **Privacidad de Datos**
- Cada empresa solo puede ver sus propias evaluaciones
- Los endpoints de API validan la empresa_id de la sesión
- No hay acceso cruzado entre empresas

---

## 🌐 Despliegue en Producción

### **Opción 1: Servidor Linux con Gunicorn**

```bash
# Instalar Gunicorn
pip install gunicorn

# Iniciar con Gunicorn (4 workers)
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

### **Opción 2: Docker**

Crea un `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python init_db.py

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "src.main:app"]
```

Construir y ejecutar:
```bash
docker build -t competencias-app .
docker run -p 5000:5000 -v $(pwd)/src/database:/app/src/database competencias-app
```

### **Opción 3: Plataformas Cloud**

#### **Heroku**
```bash
# Crear Procfile
echo "web: gunicorn src.main:app" > Procfile

# Desplegar
heroku create mi-app-competencias
git push heroku main
```

#### **Railway / Render / Fly.io**
- Subir el código a GitHub
- Conectar el repositorio
- Configurar el comando de inicio: `gunicorn src.main:app`

---

## 🔧 Configuración Avanzada

### **Cambiar el Puerto**

Edita `src/main.py`:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
```

### **Configurar Base de Datos PostgreSQL (Producción)**

1. Instalar dependencias:
```bash
pip install psycopg2-binary
```

2. Actualizar `src/main.py`:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///...')
```

3. Configurar variable de entorno:
```bash
export DATABASE_URL="postgresql://user:password@localhost/competencias_db"
```

### **Habilitar HTTPS (Recomendado en Producción)**

Usa un reverse proxy como Nginx:

```nginx
server {
    listen 443 ssl;
    server_name tudominio.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 📊 API Endpoints

### **Autenticación**

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---------------|
| POST | `/api/auth/registro-empresa` | Registrar nueva empresa | No |
| POST | `/api/auth/login` | Iniciar sesión | No |
| POST | `/api/auth/logout` | Cerrar sesión | Sí |
| GET | `/api/auth/me` | Obtener usuario actual | Sí |
| POST | `/api/auth/registro-usuario` | Crear usuario (solo admin) | Sí (Admin) |
| GET | `/api/auth/usuarios` | Listar usuarios de la empresa | Sí (Admin) |
| PUT | `/api/auth/usuarios/:id` | Actualizar usuario | Sí (Admin) |
| DELETE | `/api/auth/usuarios/:id` | Eliminar usuario | Sí (Admin) |
| POST | `/api/auth/cambiar-password` | Cambiar contraseña propia | Sí |

### **Evaluaciones**

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---------------|
| GET | `/api/competencias` | Obtener lista de competencias | No |
| GET | `/api/evaluaciones` | Listar evaluaciones de la empresa | Sí |
| GET | `/api/evaluaciones/:id` | Obtener evaluación específica | Sí |
| POST | `/api/evaluaciones` | Crear nueva evaluación | Sí |
| PUT | `/api/evaluaciones/:id` | Actualizar evaluación | Sí |
| DELETE | `/api/evaluaciones/:id` | Eliminar evaluación | Sí |
| GET | `/api/evaluaciones/:id/dashboard` | Obtener datos para dashboard | Sí |
| GET | `/api/evaluaciones/:id/plan-accion` | Obtener plan de acción | Sí |

---

## 🐛 Solución de Problemas

### **Error: "No autenticado"**
- Verifica que hayas iniciado sesión
- Las sesiones expiran después de 24 horas
- Intenta cerrar sesión y volver a iniciar

### **Error: "El código de empresa ya existe"**
- Cada empresa debe tener un código único
- Intenta con otro código (ej: ACME2025_V2)

### **Error: "El email ya está registrado"**
- Ese email ya está en uso
- Usa otro email o recupera la contraseña

### **La base de datos no se crea**
- Asegúrate de ejecutar `python init_db.py`
- Verifica que el directorio `src/database/` exista
- Revisa los permisos de escritura

### **Los gráficos no se muestran**
- Verifica que hayas guardado una evaluación
- Revisa la consola del navegador (F12) para errores
- Asegúrate de que el frontend esté compilado correctamente

---

## 📝 Notas Importantes

### **Backup de Datos**

La base de datos está en: `src/database/app.db`

Para hacer backup:
```bash
cp src/database/app.db src/database/app_backup_$(date +%Y%m%d).db
```

### **Reiniciar la Base de Datos**

⚠️ **ADVERTENCIA:** Esto eliminará todos los datos

```bash
python init_db.py
```

### **Cambiar la SECRET_KEY en Producción**

⚠️ **IMPORTANTE:** Cambia la SECRET_KEY antes de desplegar

```bash
# Generar una clave segura
python -c "import secrets; print(secrets.token_hex(32))"

# Configurar como variable de entorno
export SECRET_KEY="la-clave-generada-aqui"
```

---

## 📞 Soporte

Para preguntas o problemas:
1. Revisa esta documentación
2. Consulta los logs del servidor
3. Revisa la consola del navegador (F12)

---

## 📄 Licencia

Este software es propietario. Todos los derechos reservados.

---

## 🎯 Próximas Mejoras Sugeridas

- [ ] Panel de administración en el frontend para gestionar usuarios
- [ ] Exportación de evaluaciones a PDF/Excel
- [ ] Notificaciones por email
- [ ] Comparación de múltiples evaluaciones del mismo vendedor
- [ ] Reportes agregados por equipo
- [ ] Integración con CRM
- [ ] App móvil (React Native)

---

**Versión:** 2.0.0 (Con Autenticación)  
**Última actualización:** Octubre 2025

