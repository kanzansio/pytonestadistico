from flask import Blueprint, request, jsonify, session, make_response
from fpdf import FPDF
from datetime import datetime
from src.models.evaluacion import db, Evaluacion
from src.routes.auth import login_required
from src.routes.evaluacion import COMPETENCIAS_DATA, calcular_brecha, obtener_prioridad
import json

export_bp = Blueprint('export', __name__)

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Reporte de Evaluación de Competencias', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(5)

    def chapter_body(self, body):
        self.set_font('Arial', '', 10)
        self.multi_cell(0, 5, body)
        self.ln()

    def add_table(self, headers, data):
        self.set_font('Arial', 'B', 10)
        col_widths = [60, 30, 30, 30, 30]
        for i, header in enumerate(headers):
            self.cell(col_widths[i], 7, header, 1, 0, 'C')
        self.ln()

        self.set_font('Arial', '', 10)
        for row in data:
            for i, item in enumerate(row):
                self.cell(col_widths[i], 6, str(item), 1)
            self.ln()
        self.ln(10)


@export_bp.route('/evaluaciones/<int:evaluacion_id>/exportar', methods=['GET'])
@login_required
def export_evaluacion(evaluacion_id):
    """Exporta los resultados de una evaluación a PDF"""
    empresa_id = session.get('empresa_id')
    evaluacion = Evaluacion.query.filter_by(id=evaluacion_id, empresa_id=empresa_id).first_or_404()

    if evaluacion.estado_vendedor != 'completado' or evaluacion.estado_lider != 'completado':
        return jsonify({'error': 'La evaluación debe ser completada por ambas partes antes de exportar.'}), 400

    report_type = request.args.get('type', 'individual') # 'individual' o 'grupal'

    pdf = PDF()
    pdf.add_page()

    # --- Información General ---
    pdf.chapter_title('Información General de la Evaluación')
    info = (f"Vendedor: {evaluacion.vendedor.nombre}\n"
            f"Líder: {evaluacion.lider.nombre}\n"
            f"Fecha: {evaluacion.fecha_evaluacion.strftime('%Y-%m-%d')}")
    pdf.chapter_body(info)

    # --- Lógica de Datos ---
    competencias_lider = json.loads(evaluacion.competencias_lider_data)
    competencias_vendedor_map = {c['id']: c for c in json.loads(evaluacion.competencias_vendedor_data)}
    competencias_map = {comp['id']: comp for categoria in COMPETENCIAS_DATA for comp in categoria['items']}

    # --- Reporte Individual Detallado ---
    if report_type == 'individual':
        pdf.chapter_title('Resultados Detallados por Competencia')
        headers = ['Competencia', 'N. Deseado', 'N. Vendedor', 'N. Líder', 'Brecha']
        table_data = []
        for comp_lider in competencias_lider:
            comp_id = comp_lider.get('id')
            comp_vendedor = competencias_vendedor_map.get(comp_id)
            if comp_vendedor and comp_id in competencias_map:
                comp_data = competencias_map[comp_id]
                nivel_lider = comp_lider.get('nivel_lider')
                nivel_vendedor = comp_vendedor.get('nivel_vendedor')
                brecha = calcular_brecha(comp_data['nivel_deseado'], nivel_vendedor, nivel_lider)
                table_data.append([
                    comp_data['nombre'],
                    comp_data['nivel_deseado'],
                    nivel_vendedor,
                    nivel_lider,
                    brecha if brecha is not None else 'N/A'
                ])
        pdf.add_table(headers, table_data)

    # --- Reporte Grupal (Resumen) ---
    elif report_type == 'grupal':
        pdf.chapter_title('Resumen de Resultados del Equipo')
        # Aquí iría la lógica para promediar resultados de varias evaluaciones si fuera necesario.
        # Por ahora, mostraremos un resumen de esta única evaluación.
        total_brecha = 0
        count = 0
        for comp_lider in competencias_lider:
            comp_vendedor = competencias_vendedor_map.get(comp_lider.get('id'))
            if comp_vendedor:
                brecha = calcular_brecha(
                    competencias_map[comp_lider['id']]['nivel_deseado'],
                    comp_vendedor['nivel_vendedor'],
                    comp_lider['nivel_lider']
                )
                if brecha is not None:
                    total_brecha += brecha
                    count += 1

        avg_brecha = round(total_brecha / count, 2) if count > 0 else 0
        summary = (f"Número de Competencias Evaluadas: {count}\n"
                   f"Brecha Promedio General: {avg_brecha}")
        pdf.chapter_body(summary)

    # --- Generar Respuesta PDF ---
    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers.set('Content-Disposition', 'attachment', filename=f'reporte_evaluacion_{evaluacion_id}.pdf')
    response.headers.set('Content-Type', 'application/pdf')
    return response
