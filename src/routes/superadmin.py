from flask import Blueprint, request, jsonify
from src.models.usuario import db, Usuario, Empresa
from src.routes.auth import super_admin_required
from datetime import datetime, timedelta

superadmin_bp = Blueprint('superadmin', __name__, url_prefix='/api/superadmin')

@superadmin_bp.route('/empresas', methods=['GET'])
@super_admin_required
def get_all_empresas():
    """(Super Admin) Obtiene todas las empresas del sistema"""
    empresas = Empresa.query.all()
    return jsonify([e.to_dict() for e in empresas]), 200

@superadmin_bp.route('/usuarios', methods=['GET'])
@super_admin_required
def get_all_usuarios():
    """(Super Admin) Obtiene todos los usuarios del sistema"""
    usuarios = Usuario.query.all()
    return jsonify([u.to_dict() for u in usuarios]), 200

@superadmin_bp.route('/usuarios/<int:usuario_id>/bloquear', methods=['POST'])
@super_admin_required
def bloquear_usuario(usuario_id):
    """(Super Admin) Bloquea o desbloquea un usuario"""
    usuario = Usuario.query.get_or_404(usuario_id)
    data = request.get_json()

    if 'activo' not in data:
        return jsonify({'error': 'El campo "activo" (true/false) es requerido'}), 400

    usuario.activo = bool(data['activo'])
    db.session.commit()

    status = "desbloqueado" if usuario.activo else "bloqueado"
    return jsonify({'message': f'Usuario {status} exitosamente'}), 200

@superadmin_bp.route('/usuarios/<int:usuario_id>/restringir', methods=['POST'])
@super_admin_required
def restringir_usuario(usuario_id):
    """(Super Admin) Aplica o remueve restricciones de modo demo a un usuario"""
    usuario = Usuario.query.get_or_404(usuario_id)
    data = request.get_json()

    if 'restringir' not in data:
        return jsonify({'error': 'El campo "restringir" (true/false) es requerido'}), 400

    if data['restringir']:
        # Aplicar restricciones
        dias_demo = data.get('dias_demo', 30)
        limite_vendedores = data.get('limite_vendedores', 3)

        usuario.modo_restringido = True
        usuario.fecha_expiracion = datetime.utcnow() + timedelta(days=dias_demo)
        usuario.limite_vendedores = limite_vendedores
        message = f"Modo demo activado por {dias_demo} días con un límite de {limite_vendedores} vendedores."
    else:
        # Remover restricciones
        usuario.modo_restringido = False
        usuario.fecha_expiracion = None
        usuario.limite_vendedores = None
        message = "Modo demo desactivado."

    db.session.commit()
    return jsonify({'message': message, 'usuario': usuario.to_dict()}), 200

@superadmin_bp.route('/empresas/<int:empresa_id>/usuarios/bloquear', methods=['POST'])
@super_admin_required
def bloquear_usuarios_por_empresa(empresa_id):
    """(Super Admin) Bloquea o desbloquea todos los usuarios de una empresa"""
    data = request.get_json()
    if 'activo' not in data:
        return jsonify({'error': 'El campo "activo" (true/false) es requerido'}), 400

    activo = bool(data['activo'])
    Usuario.query.filter_by(empresa_id=empresa_id).update({'activo': activo})
    db.session.commit()

    status = "desbloqueados" if activo else "bloqueados"
    return jsonify({'message': f'Todos los usuarios de la empresa han sido {status}'}), 200
