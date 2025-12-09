from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .mongodbconnection import camiones_col, datos_col
from .decision_tree import evaluar_parametros
from datetime import datetime

class CamionViewSet(viewsets.ViewSet):
    # GET /api/camiones/
    def list(self, request):
        camiones = list(camiones_col.find({}, {"_id": 0}))
        return Response(camiones)

    # POST /api/camiones/
    def create(self, request):
        numero = request.data.get("numero_camion")
        if not numero:
            return Response({"error": "Debe enviar numero_camion"}, status=400)
        if camiones_col.find_one({"numero_camion": numero}):
            return Response({"error": "Camión ya existe"}, status=400)
        camiones_col.insert_one({"numero_camion": numero})
        return Response({"mensaje": "Camión creado correctamente"})


class DatosViewSet(viewsets.ViewSet):
    # POST /api/datos/
    def create(self, request):
        datos = request.data
        numero_camion = datos.get("numero_camion")
        if not numero_camion:
            return Response({"error": "Debe enviar numero_camion"}, status=400)
        if not camiones_col.find_one({"numero_camion": numero_camion}):
            return Response({"error": "El camión no existe"}, status=400)

        # Corregir esta línea: antes estaba `data.get(...)` -> debe ser `datos.get(...)`
        motor = datos.get("motor")
        numero_muestra = datos.get("numero_muestra")
        if not motor or not numero_muestra:
            return Response({"error": "Debe enviar motor y numero_muestra"}, status=400)

        # Tomar solo los parámetros del aceite
        parametros_aceite = {k: v for k, v in datos.items() if k in [
            "Viscosidad a 100°C","Fe","Cu","Pb","Al","Sn","Cr","Ni","Si","Na","CFe"
        ]}

        resultado = evaluar_parametros(parametros_aceite)

        # Guardar todo junto en MongoDB
        registro = {
            "numero_camion": numero_camion,
            "motor": motor,
            "numero_muestra": numero_muestra,
            "fecha": datetime.now(),
            **parametros_aceite,
            "resultado": resultado
        }
        datos_col.insert_one(registro)

        return Response({"mensaje": "Datos guardados correctamente", "resultado": resultado})

    # GET /api/datos/<numero_camion>/analisis/
    @action(detail=True, methods=['get'], url_path='analisis')
    def listar_analisis(self, request, pk=None):
        registros = list(datos_col.find({"numero_camion": pk}, {"_id": 0}))
        return Response(registros)
from django.http import HttpResponse
from docx import Document
from docx.shared import RGBColor
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from .mongodbconnection import datos_col

from django.http import HttpResponse
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from datetime import datetime
from .mongodbconnection import datos_col
from .decision_tree import evaluar_parametros

from django.http import FileResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from datetime import datetime
from .mongodbconnection import camiones_col, datos_col

# ----------- FUNCION PARA APLICAR COLOR A CELDA ----------------
def pintar_celda(celda, r, g, b):
    """ Pinta el fondo de una celda en Word """
    tc = celda._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), f"{r:02X}{g:02X}{b:02X}")
    tcPr.append(shd)


# ----------- FUNCION PARA OBTENER OBSERVACIONES ----------------
def obtener_observaciones(analisis):
    elementos = [
        "Viscosidad a 100°C", "Fe", "Cu", "Pb", "Al", "Sn",
        "Cr", "Ni", "Si", "Na", "CFe"
    ]

    observaciones = []

    # Aquí debes enlazar tu función real que evalúa cada parámetro.
    # Yo asumiré que existe evaluar_parametros_individual.
    from .decision_tree import evaluar_parametro_individual

    for elemento in elementos:
        valor = analisis.get(elemento)
        if valor is None:
            continue

        condicion = evaluar_parametro_individual(elemento, valor)

        if condicion in ["MONITOREO", "ACCION REQUERIDA"]:
            observaciones.append(f"{elemento}: {valor}")

    return ", ".join(observaciones) if observaciones else "—"

















# ----------- ENDPOINT PARA GENERAR INFORME ----------------
# views.py (copiar/pegar completo)

import io
from datetime import datetime

from django.http import HttpResponse
from rest_framework.decorators import api_view

from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from .mongodbconnection import camiones_col, datos_col


# ---------------------------
# UMBRALES Y PARÁMETROS
# ---------------------------

thresholds = {
    "Viscosidad a 100°C": {"monitoreo": 90, "accion": 90},
    "Fe": {"monitoreo": 50, "accion": 100},
    "Cu": {"monitoreo": 8, "accion": 15},
    "Pb": {"monitoreo": 7, "accion": 10},
    "Al": {"monitoreo": 8, "accion": 15},
    "Sn": {"monitoreo": 3, "accion": 5},
    "Cr": {"monitoreo": 2, "accion": 4},
    "Ni": {"monitoreo": 2, "accion": 4},
    "Si": {"monitoreo": 30, "accion": 80},
    "Na": {"monitoreo": None, "accion": 2},
    "CFe": {"monitoreo": 50, "accion": 100}
}


# ---------------------------
# FUNCTIONS
# ---------------------------

def evaluar_parametro_individual(parametro, valor):
    if parametro not in thresholds:
        return "NORMAL"

    th = thresholds[parametro]

    if th["accion"] is not None and valor >= th["accion"]:
        return "ACCION REQUERIDA"

    if th["monitoreo"] is not None and valor >= th["monitoreo"]:
        return "MONITOREO"

    return "NORMAL"


def obtener_observaciones(analisis_doc):
    obs = []
    for elem in thresholds.keys():
        valor = analisis_doc.get(elem)
        if valor is None:
            continue
        estado = evaluar_parametro_individual(elem, valor)
        if estado in ["MONITOREO", "ACCION REQUERIDA"]:
            obs.append(f"{elem}: {valor}")

    return ", ".join(obs) if obs else "—"


def pintar_celda(celda, hex_color):
    tc = celda._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


# ---------------------------
# ENDPOINT PARA GENERAR INFORME WORD
# ---------------------------

@api_view(["GET"])
def generar_informe(request):

    doc = Document()

    # ---------------------------
    # ENCABEZADO
    # ---------------------------
    titulo = doc.add_heading("Informe de Análisis de Aceite", level=1)
    titulo.alignment = 1

    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    doc.add_paragraph(f"Cliente: Manto Verde\nFecha: {fecha_hoy}")

    # ---------------------------
    # TABLA PRINCIPAL
    # ---------------------------

    tabla = doc.add_table(rows=1, cols=6)
    tabla.style = "Table Grid"

    hdr = tabla.rows[0].cells
    hdr[0].text = "Camión"
    hdr[1].text = "Motor"
    hdr[2].text = "N° Muestra"
    hdr[3].text = "Fecha"
    hdr[4].text = "Condición"
    hdr[5].text = "Observaciones"

    camiones = list(camiones_col.find({}, {"_id": 0}))
    camiones_detalle = []   # para la tabla final

    for c in camiones:
        numero = c["numero_camion"]

        ultimo = datos_col.find_one(
            {"numero_camion": numero},
            sort=[("fecha", -1)]
        )

        if not ultimo:
            continue

        fecha = ultimo["fecha"].strftime("%d/%m/%Y")
        motor = ultimo.get("motor", "—")
        muestra = ultimo.get("numero_muestra", "—")
        condicion = ultimo.get("resultado", "NORMAL")
        observaciones = obtener_observaciones(ultimo)

        row = tabla.add_row().cells
        row[0].text = numero
        row[1].text = motor
        row[2].text = str(muestra)
        row[3].text = fecha
        row[4].text = condicion
        row[5].text = observaciones

        # Pintar condición
        if condicion == "MONITOREO":
            for cel in row:
                pintar_celda(cel, "FFFF00")
        elif condicion == "ACCION REQUERIDA":
            for cel in row:
                pintar_celda(cel, "FF0000")

        # Para tabla de detalle final
        if condicion in ["MONITOREO", "ACCION REQUERIDA"]:
            camiones_detalle.append((numero, ultimo))

    # ---------------------------
    
    # ---------------------------
    # EXPORTAR WORD
    # ---------------------------

    out = io.BytesIO()
    doc.save(out)
    out.seek(0)

    response = HttpResponse(
        out.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = "attachment; filename=Informe_Aceite.docx"
    return response
