from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Evaluacion(db.Model):
    __tablename__ = 'evaluaciones'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre_vendedor = db.Column(db.String(100), nullable=False)
    nombre_lider = db.Column(db.String(100), nullable=False)
    fecha_evaluacion = db.Column(db.DateTime, default=datetime.utcnow)
    competencias_data = db.Column(db.Text, nullable=False)  # JSON con las evaluaciones
    
    # Campos de autenticación
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre_vendedor': self.nombre_vendedor,
            'nombre_lider': self.nombre_lider,
            'fecha_evaluacion': self.fecha_evaluacion.isoformat() if self.fecha_evaluacion else None,
            'competencias': json.loads(self.competencias_data) if self.competencias_data else [],
            'empresa_id': self.empresa_id,
            'usuario_id': self.usuario_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def from_dict(data):
        return Evaluacion(
            nombre_vendedor=data.get('nombre_vendedor'),
            nombre_lider=data.get('nombre_lider'),
            fecha_evaluacion=datetime.fromisoformat(data['fecha_evaluacion']) if data.get('fecha_evaluacion') else datetime.utcnow(),
            competencias_data=json.dumps(data.get('competencias', [])),
            empresa_id=data.get('empresa_id'),
            usuario_id=data.get('usuario_id')
        )

