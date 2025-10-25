from flask import Blueprint, request, jsonify, session
from src.models.evaluacion import db, Evaluacion
from src.routes.auth import login_required
from datetime import datetime
import json

evaluacion_bp = Blueprint('evaluacion', __name__)

# Datos de competencias y recursos (mismo que en Excel)
COMPETENCIAS_DATA = [
    {
        'categoria': 'MENTALIDAD (Mindset)',
        'items': [
            {
                'id': 1,
                'nombre': 'Resiliencia y Automotivación',
                'nivel_deseado': 8,
                'acciones': '• Llevar un diario de "victorias diarias"\n• Crear un ritual matutino de 10 min\n• Leer "El obstáculo es el camino"\n• Establecer un "accountability partner"',
                'preguntas': '• ¿Qué haces cuando recibes 5 "no" seguidos?\n• ¿Cuál fue la última vez que convertiste un rechazo en aprendizaje?\n• ¿Qué te motiva más: logro personal o reconocimiento?\n• ¿Cómo celebras tus pequeñas victorias?',
                'ejercicios': 'EJERCICIO: "El Análisis del Fracaso"\n1. Recuerda tu peor semana de ventas reciente\n2. Escribe 3 cosas que aprendiste\n3. Identifica 1 acción que tomaste para mejorar\n4. Comparte con tu líder cómo te fortaleció'
            },
            {
                'id': 2,
                'nombre': 'Proactividad',
                'nivel_deseado': 9,
                'acciones': '• Bloquear 30 min diarios para prospección sin que te lo pidan\n• Identificar 3 oportunidades de mejora y proponer soluciones\n• Crear un plan semanal los domingos\n• Pedir feedback proactivamente',
                'preguntas': '• ¿Cuántas veces esta semana tomaste acción sin que te lo pidieran?\n• ¿Qué problema del equipo podrías resolver tú mismo?\n• ¿Cuál es la última vez que anticipaste una necesidad del cliente?\n• ¿Esperas instrucciones o buscas oportunidades?',
                'ejercicios': 'EJERCICIO: "La Regla de las 2 Horas"\n1. Identifica la tarea más importante del día\n2. Hazla en las primeras 2 horas\n3. Registra el impacto en tus resultados\n4. Comparte con el equipo qué cambió'
            },
            {
                'id': 3,
                'nombre': 'Coachability (Capacidad de ser entrenado)',
                'nivel_deseado': 9,
                'acciones': '• Grabar 3 llamadas por semana y escucharlas\n• Implementar al menos 1 feedback en las próximas 24 horas\n• Crear un "cuaderno de aprendizaje"\n• Pedir observación en vivo a tu líder',
                'preguntas': '• ¿Cuál fue el último feedback que recibiste y qué hiciste?\n• ¿Te pones a la defensiva o lo ves como un regalo?\n• ¿Qué tan seguido pides feedback sin esperar evaluación?\n• ¿Prefieres tener razón o mejorar?',
                'ejercicios': 'EJERCICIO: "Implementación Inmediata"\n1. Escribe los 3 puntos clave de cada coaching\n2. Elige 1 para implementar HOY\n3. Envía evidencia a tu líder\n4. Reflexiona: ¿qué cambió?'
            },
            {
                'id': 4,
                'nombre': 'Orientación a Resultados',
                'nivel_deseado': 9,
                'acciones': '• Revisar tus KPIs diariamente\n• Crear un tablero visual de tu progreso\n• Establecer micro-metas semanales\n• Analizar qué actividades generan más conversión',
                'preguntas': '• ¿Sabes cuántas llamadas necesitas para cerrar 1 venta?\n• ¿Qué harías diferente si tuvieras que cumplir tu meta en la mitad del tiempo?\n• ¿Mides actividades o resultados?\n• ¿Qué estás dispuesto a sacrificar para lograr tu objetivo?',
                'ejercicios': 'EJERCICIO: "Ingeniería Inversa de tu Meta"\n1. Toma tu meta mensual\n2. Divídela por semanas, luego por días\n3. Calcula cuántas llamadas necesitas DIARIAS\n4. Comprométete a esa actividad sin excusas'
            }
        ]
    },
    {
        'categoria': 'CONOCIMIENTO (Knowledge)',
        'items': [
            {
                'id': 5,
                'nombre': 'Conocimiento del Producto/Servicio',
                'nivel_deseado': 9,
                'acciones': '• Usar el producto tú mismo durante 1 semana\n• Crear tu "cheat sheet" de características vs. beneficios\n• Entrevistar a 3 clientes: ¿por qué nos eligieron?\n• Hacer shadowing al equipo de implementación',
                'preguntas': '• ¿Puedes explicar nuestro producto a un niño de 10 años?\n• ¿Cuál es la diferencia #1 vs. competencia?\n• ¿Qué problema resolvemos que nadie más resuelve?\n• ¿Qué pregunta sobre el producto no sabes responder?',
                'ejercicios': 'EJERCICIO: "El Pitch de 30 Segundos"\n1. Grábate explicando el producto en 30 seg\n2. Muéstralo a alguien fuera de la empresa\n3. Pregunta: ¿entendiste qué hacemos?\n4. Refina hasta que la respuesta sea "sí"'
            },
            {
                'id': 6,
                'nombre': 'Conocimiento del Mercado y Competencia',
                'nivel_deseado': 8,
                'acciones': '• Suscribirte a newsletters de la industria (mínimo 2)\n• Crear tabla comparativa: Nosotros vs. Top 3\n• Solicitar demos de competencia como "cliente misterioso"\n• Leer 1 caso de estudio de la industria por semana',
                'preguntas': '• ¿Qué está pasando en la industria que afecta a nuestros clientes?\n• ¿Por qué los clientes eligen a la competencia?\n• ¿Cuál es la tendencia más grande en 12 meses?\n• ¿Qué hace la competencia mejor que nosotros?',
                'ejercicios': 'EJERCICIO: "Análisis Competitivo Semanal"\n1. Visita el sitio de 1 competidor cada lunes\n2. Identifica 1 cosa que hacen mejor\n3. Identifica 1 debilidad que podemos explotar\n4. Prepara 1 frase de diferenciación'
            },
            {
                'id': 7,
                'nombre': 'Conocimiento del Cliente Ideal (ICP)',
                'nivel_deseado': 9,
                'acciones': '• Entrevistar a tus 3 mejores clientes\n• Crear un "avatar" detallado de tu cliente ideal\n• Analizar tus últimas 10 ventas: ¿qué patrón ves?\n• Pasar 1 día con un cliente',
                'preguntas': '• ¿Puedes describir un día típico de tu cliente ideal?\n• ¿Cuál es su mayor frustración que resolvemos?\n• ¿Quién NO es nuestro cliente ideal y por qué?\n• ¿Qué métricas usa tu cliente para medir éxito?',
                'ejercicios': 'EJERCICIO: "Un Día en sus Zapatos"\n1. Elige a tu mejor cliente\n2. Investiga su industria, competencia, desafíos\n3. Escribe sus 5 mayores dolores\n4. Conecta cada dolor con nuestro producto'
            }
        ]
    },
    {
        'categoria': 'HABILIDAD (Skill)',
        'items': [
            {
                'id': 8,
                'nombre': 'Prospección en Frío',
                'nivel_deseado': 8,
                'acciones': '• Hacer 20 llamadas en frío diarias durante 2 semanas\n• Crear 3 variaciones de tu apertura y testearlas\n• Grabar tus llamadas y analizar\n• Estudiar el script de tu mejor prospector',
                'preguntas': '• ¿Cuál es tu tasa de conexión y conversión a reunión?\n• ¿Qué dices en los primeros 10 segundos?\n• ¿Cómo manejas el "no me interesa" inmediato?\n• ¿Investigas antes de llamar?',
                'ejercicios': 'EJERCICIO: "La Hora del Poder"\n1. Bloquea 1 hora sin distracciones\n2. Haz 20 llamadas (1 cada 3 min)\n3. Usa: Presentación (5s) + Valor (10s) + Pregunta\n4. Registra conversaciones reales logradas'
            },
            {
                'id': 9,
                'nombre': 'Calificación de Leads (Discovery/BANT)',
                'nivel_deseado': 9,
                'acciones': '• Crear tu checklist de calificación (BANT)\n• Practicar 10 preguntas abiertas con un colega\n• Analizar últimas 5 oportunidades perdidas\n• Implementar regla 80/20: cliente habla 80%',
                'preguntas': '• ¿Cómo sabes si un lead vale la pena perseguir?\n• ¿Qué preguntas haces para descubrir presupuesto?\n• ¿Cómo identificas al verdadero tomador de decisiones?\n• ¿Alguna vez has descalificado un lead?',
                'ejercicios': 'EJERCICIO: "Las 7 Preguntas Mágicas"\n1. ¿Qué te llevó a buscar una solución ahora?\n2. ¿Qué pasa si no resuelves esto en 6 meses?\n3. ¿Quién más está involucrado en la decisión?\n4. Memoriza y usa en cada Discovery'
            },
            {
                'id': 10,
                'nombre': 'Comunicación de Valor',
                'nivel_deseado': 9,
                'acciones': '• Crear 3 historias de éxito (Antes-Después-Puente)\n• Practicar tu pitch en 30, 60 y 90 segundos\n• Eliminar jerga técnica: habla en ROI\n• Grabar tu presentación y eliminar muletillas',
                'preguntas': '• ¿Hablas de características o de resultados?\n• ¿Puedes cuantificar el valor que entregas?\n• ¿Conectas tu solución con objetivos de negocio?\n• ¿Usas historias o solo datos?',
                'ejercicios': 'EJERCICIO: "Antes-Después-Puente"\n1. Elige un caso de éxito real\n2. ANTES: El cliente tenía X problema\n3. DESPUÉS: Ahora tiene Y resultado\n4. PUENTE: Logramos esto con Z solución'
            },
            {
                'id': 11,
                'nombre': 'Manejo de Objeciones',
                'nivel_deseado': 9,
                'acciones': '• Crear documento con 10 objeciones comunes y respuestas\n• Practicar role-playing 30 min/semana\n• Estudiar técnica "Sentir-Sintió-Encontró"\n• Grabar cómo manejas objeciones reales',
                'preguntas': '• ¿Cuál es la objeción que más te cuesta manejar?\n• ¿Anticipas objeciones o solo reaccionas?\n• ¿Te pones a la defensiva o mantienes calma?\n• ¿Cómo diferencias objeción real de excusa?',
                'ejercicios': 'EJERCICIO: "Sentir-Sintió-Encontró"\nPara "Es muy caro":\n1. SENTIR: "Entiendo, la inversión es importante"\n2. SINTIÓ: "Otros sintieron lo mismo"\n3. ENCONTRÓ: "Recuperaron inversión en 3 meses"'
            },
            {
                'id': 12,
                'nombre': 'Negociación y Cierre',
                'nivel_deseado': 9,
                'acciones': '• Leer "Never Split the Difference"\n• Practicar cierres de prueba\n• Crear 3 paquetes de precios (bueno, mejor, premium)\n• Analizar tus últimos 5 cierres',
                'preguntas': '• ¿Cuándo y cómo pides el cierre?\n• ¿Ofreces descuentos demasiado rápido?\n• ¿Cómo manejas el silencio después del precio?\n• ¿Qué haces cuando dicen "déjame pensarlo"?',
                'ejercicios': 'EJERCICIO: "El Cierre Asumido"\n1. Después de confirmar valor: "¿Cuándo te gustaría comenzar?"\n2. SILENCIO (cuenta hasta 10)\n3. Si dice "necesito pensarlo": "¿Qué específicamente?"\n4. Aísla objeción y resuelve'
            },
            {
                'id': 13,
                'nombre': 'Seguimiento Post-Venta',
                'nivel_deseado': 8,
                'acciones': '• Crear calendario de seguimiento (día 1, 7, 30, 90)\n• Llamar a 5 clientes solo para preguntar "¿cómo va?"\n• Implementar NPS en tu base de clientes\n• Crear programa de referidos',
                'preguntas': '• ¿Cuándo contactaste a un cliente sin venderle algo?\n• ¿Qué % de tus ventas vienen de referidos?\n• ¿Sabes qué tan satisfechos están tus clientes?\n• ¿Tienes un proceso sistemático de seguimiento?',
                'ejercicios': 'EJERCICIO: "La Llamada de Valor"\n1. Llama a 3 clientes actuales esta semana\n2. Di: "Solo quería saber cómo va todo"\n3. Escucha activamente (no vendas)\n4. Termina: "¿Conoces a alguien que se beneficiaría?"'
            }
        ]
    },
    {
        'categoria': 'DISCIPLINA Y HÁBITOS (Discipline)',
        'items': [
            {
                'id': 14,
                'nombre': 'Gestión del Pipeline (Embudo)',
                'nivel_deseado': 9,
                'acciones': '• Revisar tu pipeline DIARIAMENTE\n• Si una oportunidad lleva +30 días sin avance, calificarla o descartarla\n• Mantener al menos 3x tu meta en pipeline\n• Crear alertas para oportunidades estancadas',
                'preguntas': '• ¿Cuántas oportunidades tienes en cada etapa ahora?\n• ¿Cuál es tu tasa de conversión por etapa?\n• ¿Cuánto tiempo promedio pasa una oportunidad en tu pipeline?\n• ¿Tienes oportunidades "zombies"?',
                'ejercicios': 'EJERCICIO: "Limpieza de Pipeline"\n1. Identifica oportunidades con +30 días sin actividad\n2. Para cada una: ¿Reactivar, Descalificar o Cerrar?\n3. Toma acción en 24 horas\n4. Mantén limpio cada viernes'
            },
            {
                'id': 15,
                'nombre': 'Uso del CRM',
                'nivel_deseado': 8,
                'acciones': '• Bloquear últimos 15 min del día para actualizar CRM\n• Crear plantillas de notas para estandarizar\n• Usar CRM en móvil para actualizar en tiempo real\n• Configurar recordatorios automáticos',
                'preguntas': '• ¿Tu CRM refleja la realidad?\n• ¿Cuándo perdiste información por no registrarla?\n• ¿Usas el CRM como herramienta o como obligación?\n• ¿Otro vendedor podría retomar tus oportunidades con la info del CRM?',
                'ejercicios': 'EJERCICIO: "Ritual de Cierre del Día"\n1. 4:45 PM - Detén toda actividad\n2. Actualiza TODAS las interacciones del día\n3. Programa próxima acción para cada oportunidad\n4. Hazlo durante 21 días'
            },
            {
                'id': 16,
                'nombre': 'Planificación Semanal',
                'nivel_deseado': 8,
                'acciones': '• Dedicar 30 min cada domingo para planificar\n• Bloquear tiempo para prospección (no negociable)\n• Definir tus 3 prioridades de la semana\n• Revisar cada viernes: ¿cumpliste tu plan?',
                'preguntas': '• ¿Empiezas la semana con un plan claro?\n• ¿Cuántas horas dedicas a actividades que generan ingresos?\n• ¿Tienes bloques protegidos para prospección?\n• ¿Qué tan seguido terminas sin cumplir objetivos?',
                'ejercicios': 'EJERCICIO: "Planificación Dominical"\n1. Revisa tu meta y dónde estás\n2. Define 3 oportunidades más importantes\n3. Bloquea 1 hora diaria de prospección\n4. El viernes revisa: ¿qué % cumpliste?'
            }
        ]
    }
]

def calcular_brecha(nivel_deseado, nivel_vendedor, nivel_lider):
    """Calcula la brecha entre nivel deseado y promedio de evaluaciones"""
    if nivel_vendedor is None or nivel_lider is None:
        return None
    promedio_real = (nivel_vendedor + nivel_lider) / 2
    return round(nivel_deseado - promedio_real, 1)

def obtener_prioridad(brecha):
    """Determina la prioridad según el tamaño de la brecha"""
    if brecha is None:
        return None
    if brecha >= 4:
        return 'ALTA'
    elif brecha >= 2:
        return 'MEDIA'
    else:
        return 'BAJA'

@evaluacion_bp.route('/competencias', methods=['GET'])
def get_competencias():
    """Obtiene la lista de competencias con sus recursos"""
    return jsonify(COMPETENCIAS_DATA), 200

@evaluacion_bp.route('/evaluaciones', methods=['GET'])
@login_required
def get_evaluaciones():
    """Obtiene todas las evaluaciones de la empresa del usuario"""
    empresa_id = session.get('empresa_id')
    evaluaciones = Evaluacion.query.filter_by(empresa_id=empresa_id).order_by(Evaluacion.created_at.desc()).all()
    return jsonify([e.to_dict() for e in evaluaciones]), 200

@evaluacion_bp.route('/evaluaciones/<int:evaluacion_id>', methods=['GET'])
@login_required
def get_evaluacion(evaluacion_id):
    """Obtiene una evaluación específica de la empresa del usuario"""
    empresa_id = session.get('empresa_id')
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()
    return jsonify(evaluacion.to_dict()), 200

from src.models.usuario import Usuario

@evaluacion_bp.route('/evaluaciones', methods=['POST'])
@login_required # Debería ser @admin_required
def create_evaluacion():
    """Crea (inicia) una nueva evaluación para un vendedor"""
    data = request.get_json()
    
    if not data.get('vendedor_id'):
        return jsonify({'error': 'El ID del vendedor es requerido'}), 400
    
    lider_id = session.get('user_id')
    empresa_id = session.get('empresa_id')
    
    # Verificar que el vendedor existe y pertenece a la misma empresa
    vendedor = Usuario.query.filter_by(id=data['vendedor_id'], empresa_id=empresa_id, rol='usuario').first()
    if not vendedor:
        return jsonify({'error': 'Vendedor no encontrado o no pertenece a tu empresa'}), 404

    # Verificar si ya existe una evaluación pendiente para este vendedor
    evaluacion_existente = Evaluacion.query.filter_by(vendedor_id=data['vendedor_id'], lider_id=lider_id).filter(
        (Evaluacion.estado_lider == 'pendiente') | (Evaluacion.estado_vendedor == 'pendiente')
    ).first()
    if evaluacion_existente:
        return jsonify({'error': 'Ya existe una evaluación en progreso para este vendedor.'}), 409

    evaluacion = Evaluacion(
        vendedor_id=data['vendedor_id'],
        lider_id=lider_id,
        empresa_id=empresa_id
    )
    db.session.add(evaluacion)
    db.session.commit()
    
    return jsonify(evaluacion.to_dict()), 201

@evaluacion_bp.route('/evaluaciones/<int:evaluacion_id>/respuesta', methods=['PUT'])
@login_required
def submit_respuesta_evaluacion(evaluacion_id):
    """Guarda la respuesta de una evaluación para el usuario actual (vendedor o líder)"""
    empresa_id = session.get('empresa_id')
    user_id = session.get('user_id')
    rol = session.get('rol')
    
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()
    
    # Verificar que el usuario actual es parte de esta evaluación
    if user_id not in [evaluacion.vendedor_id, evaluacion.lider_id]:
        return jsonify({'error': 'No tienes permiso para responder a esta evaluación'}), 403

    data = request.get_json()
    if 'competencias' not in data:
        return jsonify({'error': 'El campo "competencias" es requerido'}), 400

    competencias_json = json.dumps(data['competencias'])

    if rol == 'usuario' and user_id == evaluacion.vendedor_id:
        if evaluacion.estado_vendedor == 'completado':
            return jsonify({'error': 'Ya has completado tu parte de la evaluación'}), 400
        evaluacion.competencias_vendedor_data = competencias_json
        evaluacion.estado_vendedor = 'completado'
    elif rol == 'admin' and user_id == evaluacion.lider_id:
        if evaluacion.estado_lider == 'completado':
            return jsonify({'error': 'Ya has completado tu parte de la evaluación'}), 400
        evaluacion.competencias_lider_data = competencias_json
        evaluacion.estado_lider = 'completado'
    else:
        return jsonify({'error': 'Tu rol no coincide con la parte de la evaluación que intentas completar'}), 403

    evaluacion.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify(evaluacion.to_dict()), 200

@evaluacion_bp.route('/evaluaciones/<int:evaluacion_id>', methods=['DELETE'])
@login_required
def delete_evaluacion(evaluacion_id):
    """Elimina una evaluación"""
    empresa_id = session.get('empresa_id')
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()
    db.session.delete(evaluacion)
    db.session.commit()
    
    return jsonify({'message': 'Evaluación eliminada exitosamente'}), 200

@evaluacion_bp.route('/evaluaciones/<int:evaluacion_id>/plan-accion', methods=['GET'])
@login_required
def get_plan_accion(evaluacion_id):
    """Genera el plan de acción automático si la evaluación está completa"""
    empresa_id = session.get('empresa_id')
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()

    # Verificar que ambas partes estén completas
    if evaluacion.estado_vendedor != 'completado' or evaluacion.estado_lider != 'completado':
        return jsonify({'error': 'La evaluación aún no ha sido completada por ambas partes.'}), 400

    competencias_lider = json.loads(evaluacion.competencias_lider_data)
    competencias_vendedor_map = {c['id']: c for c in json.loads(evaluacion.competencias_vendedor_data)}

    # Crear un mapa de competencias por ID
    competencias_map = {comp['id']: comp for categoria in COMPETENCIAS_DATA for comp in categoria['items']}
    
    plan_items = []
    for comp_lider in competencias_lider:
        comp_id = comp_lider.get('id')
        comp_vendedor = competencias_vendedor_map.get(comp_id)
        
        if comp_vendedor and comp_id in competencias_map:
            comp_data = competencias_map[comp_id]
            nivel_lider = comp_lider.get('nivel_lider')
            nivel_vendedor = comp_vendedor.get('nivel_vendedor')

            brecha = calcular_brecha(comp_data['nivel_deseado'], nivel_vendedor, nivel_lider)
            
            if brecha is not None and brecha >= 2:
                plan_items.append({
                    'competencia': comp_data['nombre'],
                    'brecha': brecha,
                    'prioridad': obtener_prioridad(brecha),
                    'nivel_deseado': comp_data['nivel_deseado'],
                    'nivel_real': round((nivel_vendedor + nivel_lider) / 2, 1),
                    'acciones': comp_data['acciones'],
                    'preguntas': comp_data['preguntas'],
                    'ejercicios': comp_data['ejercicios']
                })
    
    plan_items.sort(key=lambda x: x['brecha'], reverse=True)
    
    return jsonify({
        'evaluacion_id': evaluacion_id,
        'vendedor_nombre': evaluacion.vendedor.nombre,
        'lider_nombre': evaluacion.lider.nombre,
        'fecha_evaluacion': evaluacion.fecha_evaluacion.isoformat(),
        'plan_items': plan_items
    }), 200

@evaluacion_bp.route('/evaluaciones/<int:evaluacion_id>/dashboard', methods=['GET'])
@login_required
def get_dashboard_data(evaluacion_id):
    """Obtiene los datos para el dashboard si la evaluación está completa"""
    empresa_id = session.get('empresa_id')
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()

    # Verificar que ambas partes estén completas
    if evaluacion.estado_vendedor != 'completado' or evaluacion.estado_lider != 'completado':
        return jsonify({'error': 'La evaluación aún no ha sido completada por ambas partes.'}), 400

    competencias_lider = json.loads(evaluacion.competencias_lider_data)
    competencias_vendedor_map = {c['id']: c for c in json.loads(evaluacion.competencias_vendedor_data)}

    # Crear un mapa de competencias por ID
    competencias_map = {comp['id']: comp for categoria in COMPETENCIAS_DATA for comp in categoria['items']}
    
    dashboard_data = []
    for comp_lider in competencias_lider:
        comp_id = comp_lider.get('id')
        comp_vendedor = competencias_vendedor_map.get(comp_id)
        
        if comp_vendedor and comp_id in competencias_map:
            comp_data = competencias_map[comp_id]
            nivel_lider = comp_lider.get('nivel_lider')
            nivel_vendedor = comp_vendedor.get('nivel_vendedor')

            brecha = calcular_brecha(comp_data['nivel_deseado'], nivel_vendedor, nivel_lider)
            nivel_real = round((nivel_vendedor + nivel_lider) / 2, 1) if nivel_vendedor and nivel_lider else None
            
            dashboard_data.append({
                'competencia': comp_data['nombre'],
                'nivel_deseado': comp_data['nivel_deseado'],
                'nivel_vendedor': nivel_vendedor,
                'nivel_lider': nivel_lider,
                'nivel_real': nivel_real,
                'brecha': brecha,
                'prioridad': obtener_prioridad(brecha) if brecha is not None else None
            })
    
    return jsonify({
        'evaluacion_id': evaluacion_id,
        'vendedor_nombre': evaluacion.vendedor.nombre,
        'lider_nombre': evaluacion.lider.nombre,
        'fecha_evaluacion': evaluacion.fecha_evaluacion.isoformat(),
        'competencias': dashboard_data
    }), 200

@evaluacion_bp.route('/evaluaciones/status', methods=['GET'])
@login_required # Debería ser @admin_required
def get_evaluaciones_status():
    """(Admin) Obtiene el estado de todas las evaluaciones de sus vendedores"""
    lider_id = session.get('user_id')

    evaluaciones = Evaluacion.query.filter_by(lider_id=lider_id).order_by(Evaluacion.created_at.desc()).all()

    status_data = [{
        'evaluacion_id': e.id,
        'vendedor_id': e.vendedor_id,
        'vendedor_nombre': e.vendedor.nombre,
        'estado_vendedor': e.estado_vendedor,
        'estado_lider': e.estado_lider,
        'fecha_creacion': e.created_at.isoformat()
    } for e in evaluaciones]

    return jsonify(status_data), 200
