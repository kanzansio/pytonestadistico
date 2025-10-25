"""
Script para inicializar la base de datos
"""
import os
import sys

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(__file__))

from src.main import app, db
from src.models.usuario import Empresa, Usuario
from src.models.evaluacion import Evaluacion

def init_database():
    """Inicializa la base de datos creando todas las tablas"""
    with app.app_context():
        # Eliminar todas las tablas existentes
        db.drop_all()
        print("✓ Tablas antiguas eliminadas")
        
        # Crear todas las tablas
        db.create_all()
        print("✓ Tablas nuevas creadas:")
        print("  - empresas")
        print("  - usuarios")
        print("  - evaluaciones")
        
        print("\n✅ Base de datos inicializada exitosamente")
        print("\nPróximos pasos:")
        print("1. Registra tu primera empresa usando el endpoint POST /api/auth/registro-empresa")
        print("2. Inicia sesión con el usuario administrador")
        print("3. Comienza a crear evaluaciones")

if __name__ == '__main__':
    init_database()

