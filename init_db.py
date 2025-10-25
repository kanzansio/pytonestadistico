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
        
        # Crear usuario Super Admin
        super_admin_email = os.environ.get('SUPER_ADMIN_EMAIL', 'superadmin@example.com')
        super_admin_password = os.environ.get('SUPER_ADMIN_PASSWORD', 'superadmin123')

        if not Usuario.query.filter_by(email=super_admin_email).first():
            super_admin = Usuario(
                email=super_admin_email,
                nombre='Super Administrador',
                rol='super_admin',
                empresa_id=None # No pertenece a ninguna empresa
            )
            super_admin.set_password(super_admin_password)
            db.session.add(super_admin)
            db.session.commit()
            print("\n✓ Usuario Super Admin creado:")
            print(f"  - Email: {super_admin_email}")
            print(f"  - Password: {super_admin_password}")

        print("\n✅ Base de datos inicializada exitosamente")
        print("\nPróximos pasos:")
        print("1. Inicia sesión como Super Admin para gestionar empresas.")
        print("2. O registra tu primera empresa usando el endpoint POST /api/auth/registro-empresa")

if __name__ == '__main__':
    init_database()

