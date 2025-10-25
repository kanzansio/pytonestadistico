from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Evaluacion(db.Model):
    __tablename__ = 'evaluaciones'
    
    id = db.Column(db.Integer, primary_key=True)

    # Foreign keys to Usuario model
    vendedor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    lider_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    # Relationships
    vendedor = db.relationship('Usuario', foreign_keys=[vendedor_id])
    lider = db.relationship('Usuario', foreign_keys=[lider_id])

    fecha_evaluacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Separate data fields for each role
    competencias_vendedor_data = db.Column(db.Text, nullable=True)  # JSON
    competencias_lider_data = db.Column(db.Text, nullable=True)  # JSON

    # Status fields
    estado_vendedor = db.Column(db.String(20), default='pendiente') # 'pendiente' or 'completado'
    estado_lider = db.Column(db.String(20), default='pendiente') # 'pendiente' or 'completado'

    # Authentication field
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'vendedor_id': self.vendedor_id,
            'lider_id': self.lider_id,
            'fecha_evaluacion': self.fecha_evaluacion.isoformat() if self.fecha_evaluacion else None,
            'competencias_vendedor': json.loads(self.competencias_vendedor_data) if self.competencias_vendedor_data else [],
            'competencias_lider': json.loads(self.competencias_lider_data) if self.competencias_lider_data else [],
            'estado_vendedor': self.estado_vendedor,
            'estado_lider': self.estado_lider,
            'empresa_id': self.empresa_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

