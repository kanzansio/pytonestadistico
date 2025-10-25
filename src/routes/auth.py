from flask import Blueprint, request, jsonify, session, current_app
from src.models.usuario import db, Usuario, Empresa
from datetime import datetime
from functools import wraps
from itsdangerous import URLSafeTimedSerializer

auth_bp = Blueprint('auth', __name__)

# Decorador para requerir autenticación
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'No autenticado'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Decorador para requerir rol de super_admin
def super_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'No autenticado'}), 401

        usuario = Usuario.query.get(session['user_id'])
        if not usuario or usuario.rol != 'super_admin':
            return jsonify({'error': 'Acceso denegado. Se requiere rol de súper administrador'}), 403

        return f(*args, **kwargs)
    return decorated_function

# Decorador para requerir rol de admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'No autenticado'}), 401
        
        usuario = Usuario.query.get(session['user_id'])
        if not usuario or usuario.rol != 'admin':
            return jsonify({'error': 'Acceso denegado. Se requiere rol de administrador'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/registro-empresa', methods=['POST'])
def registro_empresa():
    """Registra una nueva empresa con su primer usuario administrador"""
    data = request.get_json()
    
    # Validar datos requeridos
    required_fields = ['nombre_empresa', 'codigo_empresa', 'nombre_admin', 'email_admin', 'password_admin']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'Campo requerido: {field}'}), 400
    
    # Verificar que el código de empresa no exista
    if Empresa.query.filter_by(codigo=data['codigo_empresa']).first():
        return jsonify({'error': 'El código de empresa ya existe'}), 400
    
    # Verificar que el email no exista
    if Usuario.query.filter_by(email=data['email_admin']).first():
        return jsonify({'error': 'El email ya está registrado'}), 400
    
    try:
        # Crear empresa
        empresa = Empresa(
            nombre=data['nombre_empresa'],
            codigo=data['codigo_empresa']
        )
        db.session.add(empresa)
        db.session.flush()  # Para obtener el ID de la empresa
        
        # Crear usuario administrador
        admin = Usuario(
            email=data['email_admin'],
            nombre=data['nombre_admin'],
            rol='admin',
            empresa_id=empresa.id
        )
        admin.set_password(data['password_admin'])
        
        db.session.add(admin)
        db.session.commit()
        
        return jsonify({
            'message': 'Empresa y administrador creados exitosamente',
            'empresa': empresa.to_dict(),
            'usuario': admin.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/registro-usuario', methods=['POST'])
@admin_required
def registro_usuario():
    """Registra un nuevo usuario en la empresa del admin (solo admins pueden crear usuarios)"""
    data = request.get_json()
    
    # Validar datos requeridos
    required_fields = ['nombre', 'email', 'password']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'Campo requerido: {field}'}), 400
    
    # Verificar que el email no exista
    if Usuario.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'El email ya está registrado'}), 400
    
    try:
        # Obtener empresa del admin actual
        admin = Usuario.query.get(session['user_id'])
        
        # Crear nuevo usuario
        usuario = Usuario(
            email=data['email'],
            nombre=data['nombre'],
            rol=data.get('rol', 'usuario'),  # Por defecto 'usuario'
            empresa_id=admin.empresa_id
        )
        usuario.set_password(data['password'])
        
        db.session.add(usuario)
        db.session.commit()
        
        return jsonify({
            'message': 'Usuario creado exitosamente',
            'usuario': usuario.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Inicia sesión de usuario"""
    data = request.get_json()
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email y contraseña son requeridos'}), 400
    
    usuario = Usuario.query.filter_by(email=data['email']).first()
    
    if not usuario or not usuario.check_password(data['password']):
        return jsonify({'error': 'Email o contraseña incorrectos'}), 401
    
    if not usuario.activo:
        return jsonify({'error': 'Usuario inactivo. Contacte al administrador'}), 403
    
    # Actualizar último login
    usuario.last_login = datetime.utcnow()
    db.session.commit()
    
    # Crear sesión
    session['user_id'] = usuario.id
    session['empresa_id'] = usuario.empresa_id
    session['rol'] = usuario.rol
    
    return jsonify({
        'message': 'Login exitoso',
        'usuario': usuario.to_dict()
    }), 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Cierra sesión de usuario"""
    session.clear()
    return jsonify({'message': 'Logout exitoso'}), 200

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    """Obtiene información del usuario actual"""
    usuario = Usuario.query.get(session['user_id'])
    if not usuario:
        return jsonify({'error': 'Usuario no encontrado'}), 404
    
    return jsonify(usuario.to_dict()), 200

@auth_bp.route('/usuarios', methods=['GET'])
@admin_required
def get_usuarios():
    """Obtiene todos los usuarios de la empresa (solo admins)"""
    admin = Usuario.query.get(session['user_id'])
    usuarios = Usuario.query.filter_by(empresa_id=admin.empresa_id).all()
    
    return jsonify([u.to_dict(include_empresa=False) for u in usuarios]), 200

@auth_bp.route('/usuarios/<int:usuario_id>', methods=['PUT'])
@admin_required
def update_usuario(usuario_id):
    """Actualiza un usuario (solo admins)"""
    admin = Usuario.query.get(session['user_id'])
    usuario = Usuario.query.get(usuario_id)
    
    if not usuario or usuario.empresa_id != admin.empresa_id:
        return jsonify({'error': 'Usuario no encontrado'}), 404
    
    data = request.get_json()
    
    if data.get('nombre'):
        usuario.nombre = data['nombre']
    if data.get('rol') and data['rol'] in ['admin', 'usuario']:
        usuario.rol = data['rol']
    if 'activo' in data:
        usuario.activo = data['activo']
    if data.get('password'):
        usuario.set_password(data['password'])
    
    db.session.commit()
    
    return jsonify({
        'message': 'Usuario actualizado exitosamente',
        'usuario': usuario.to_dict(include_empresa=False)
    }), 200

@auth_bp.route('/usuarios/<int:usuario_id>', methods=['DELETE'])
@admin_required
def delete_usuario(usuario_id):
    """Elimina un usuario (solo admins)"""
    admin = Usuario.query.get(session['user_id'])
    usuario = Usuario.query.get(usuario_id)
    
    if not usuario or usuario.empresa_id != admin.empresa_id:
        return jsonify({'error': 'Usuario no encontrado'}), 404
    
    # No permitir que el admin se elimine a sí mismo
    if usuario.id == admin.id:
        return jsonify({'error': 'No puedes eliminar tu propia cuenta'}), 400
    
    db.session.delete(usuario)
    db.session.commit()
    
    return jsonify({'message': 'Usuario eliminado exitosamente'}), 200

@auth_bp.route('/cambiar-password', methods=['POST'])
@login_required
def cambiar_password():
    """Permite al usuario cambiar su propia contraseña"""
    data = request.get_json()
    
    if not data.get('password_actual') or not data.get('password_nueva'):
        return jsonify({'error': 'Contraseña actual y nueva son requeridas'}), 400
    
    usuario = Usuario.query.get(session['user_id'])
    
    if not usuario.check_password(data['password_actual']):
        return jsonify({'error': 'Contraseña actual incorrecta'}), 401
    
    usuario.set_password(data['password_nueva'])
    db.session.commit()
    
    return jsonify({'message': 'Contraseña actualizada exitosamente'}), 200

@auth_bp.route('/generar-token-vendedor', methods=['POST'])
@admin_required
def generar_token_vendedor():
    """(Admin) Genera un token de registro para un nuevo vendedor"""
    admin = Usuario.query.get(session['user_id'])

    # Validar restricciones de modo demo
    if admin.modo_restringido:
        if admin.fecha_expiracion and datetime.utcnow() > admin.fecha_expiracion:
            return jsonify({'error': 'Tu período de demostración ha expirado.'}), 403

        vendedores_actuales = Usuario.query.filter_by(empresa_id=admin.empresa_id, rol='usuario').count()
        if admin.limite_vendedores is not None and vendedores_actuales >= admin.limite_vendedores:
            return jsonify({'error': f'Has alcanzado el límite de {admin.limite_vendedores} vendedores para tu cuenta demo.'}), 403

    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    token = s.dumps({'empresa_id': admin.empresa_id, 'admin_id': admin.id})

    # Aquí podrías enviar el token por email, por ahora lo devolvemos en la respuesta
    # url_registro = url_for('auth.registro_vendedor', token=token, _external=True)

    return jsonify({'token': token}), 200

@auth_bp.route('/registro-vendedor/<token>', methods=['POST'])
def registro_vendedor(token):
    """(Público) Registra un vendedor usando un token de invitación"""
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        data_token = s.loads(token, max_age=86400) # Token válido por 24 horas
    except Exception:
        return jsonify({'error': 'El token es inválido o ha expirado'}), 400

    data_request = request.get_json()
    required_fields = ['nombre', 'email', 'password']
    if not all(field in data_request for field in required_fields):
        return jsonify({'error': 'Nombre, email y password son requeridos'}), 400

    if Usuario.query.filter_by(email=data_request['email']).first():
        return jsonify({'error': 'El email ya está registrado'}), 400

    try:
        vendedor = Usuario(
            email=data_request['email'],
            nombre=data_request['nombre'],
            rol='usuario',
            empresa_id=data_token['empresa_id']
        )
        vendedor.set_password(data_request['password'])
        db.session.add(vendedor)
        db.session.commit()
        return jsonify({'message': 'Vendedor registrado exitosamente', 'usuario': vendedor.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
