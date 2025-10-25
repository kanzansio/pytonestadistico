from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from src.models.evaluacion import db

class Empresa(db.Model):
    __tablename__ = 'empresas'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False, unique=True)
    codigo = db.Column(db.String(50), nullable=False, unique=True)  # Código único de empresa
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con usuarios
    usuarios = db.relationship('Usuario', backref='empresa', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'codigo': self.codigo,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(200), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(20), default='usuario')  # 'admin', 'usuario' o 'super_admin'
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=True) # Super admin no pertenece a ninguna empresa
    activo = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Campos para modo restringido/demo
    modo_restringido = db.Column(db.Boolean, default=False)
    fecha_expiracion = db.Column(db.DateTime, nullable=True)
    limite_vendedores = db.Column(db.Integer, nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self, include_empresa=True):
        data = {
            'id': self.id,
            'email': self.email,
            'nombre': self.nombre,
            'rol': self.rol,
            'empresa_id': self.empresa_id,
            'activo': self.activo,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        if include_empresa and self.empresa:
            data['empresa'] = self.empresa.to_dict()
        return data

