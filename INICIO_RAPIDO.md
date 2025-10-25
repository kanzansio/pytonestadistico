# 🚀 Guía de Inicio Rápido

## Instalación en 5 Minutos

### 1. Instalar Dependencias del Backend

```bash
cd competencias_app

# Crear entorno virtual
python3.11 -m venv venv

# Activar entorno virtual
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Inicializar la Base de Datos

```bash
python init_db.py
```

Deberías ver:
```
✅ Base de datos inicializada exitosamente
```

### 3. Iniciar el Servidor

```bash
python src/main.py
```

Deberías ver:
```
* Running on http://127.0.0.1:5000
```

### 4. Abrir en el Navegador

Abre: **http://localhost:5000**

---

## Primer Uso

### 1. Registrar tu Empresa

1. Haz clic en **"Registrar Empresa"**
2. Completa:
   - Nombre de la Empresa: `Mi Empresa`
   - Código de Empresa: `MIEMPRESA2025`
   - Nombre del Admin: `Tu Nombre`
   - Email: `tu@email.com`
   - Contraseña: `password123` (cámbiala después)
3. Haz clic en **"Registrar Empresa"**

### 2. Iniciar Sesión

1. Ingresa el email y contraseña que acabas de crear
2. Haz clic en **"Iniciar Sesión"**

### 3. Crear tu Primera Evaluación

1. En la pestaña **"Nueva Evaluación"**:
   - Nombre del Vendedor: `Carlos Rodríguez`
   - Nombre del Líder: `Ana Martínez`
2. Completa las evaluaciones (1-10) para cada competencia
3. Haz clic en **"Guardar Evaluación"**

### 4. Ver Resultados

- **Dashboard:** Gráficos automáticos de brechas
- **Plan de Acción:** Recursos de coaching generados automáticamente
- **Historial:** Todas tus evaluaciones guardadas

---

## ¿Problemas?

### El servidor no inicia
```bash
# Verifica que el entorno virtual esté activado
source venv/bin/activate

# Reinstala dependencias
pip install -r requirements.txt
```

### Error de base de datos
```bash
# Reinicializa la base de datos
python init_db.py
```

### No puedo registrar empresa
- Verifica que el código de empresa sea único
- Usa un email diferente si ya existe

---

## Siguiente Paso

Lee el **README.md** completo para:
- Despliegue en producción
- Configuración avanzada
- Gestión de usuarios
- API endpoints

---

¡Listo! Ya puedes comenzar a evaluar competencias 🎉

