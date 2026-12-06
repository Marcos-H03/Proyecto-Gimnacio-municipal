"""Exportación de información a PDF, Word, Excel y CSV.

Este módulo no depende de la interfaz: recibe qué categorías, columnas y filtros
exportar, consulta SQLite (operaciones.py) y escribe los archivos.

Formatos:
    pdf   -> ReportLab
    docx  -> python-docx
    xlsx  -> openpyxl
    csv   -> módulo csv de Python (UTF-8 con BOM, separador «;», abre bien en Excel)
    gdocs -> un .docx pensado para subirlo a Google Drive y abrirlo con Google
             Docs. NO hay conexión con Google ni se piden credenciales.
"""

import csv
import os
import re
from datetime import datetime
from xml.sax.saxutils import escape

from config import AZUL_CLARO, AZUL_OSCURO, NOMBRE_APP
from operaciones import (
    CATEGORIAS_EXPORTACION, columnas_categoria, filtros_aplicables,
    listar_comisiones, listar_cursos, obtener_datos_exportacion, titulo_categoria,
)

# Formatos disponibles: clave -> (nombre que ve la persona, extensión)
FORMATOS = {
    "pdf": ("PDF", ".pdf"),
    "docx": ("Word (.docx)", ".docx"),
    "xlsx": ("Excel (.xlsx)", ".xlsx"),
    "csv": ("CSV", ".csv"),
    "gdocs": ("Google Docs (.docx para subir a Drive)", ".docx"),
}


class ErrorExportacion(Exception):
    """Error esperable (sin datos, falta una librería, archivo en uso...)."""


# ----------------------------------------------------------------------
# Preparación de los datos
# ----------------------------------------------------------------------
def describir_filtros(clave, filtros):
    """Texto legible con los filtros que realmente aplican a una categoría."""
    filtros = filtros or {}
    admitidos = filtros_aplicables(clave)
    partes = []
    if "texto" in admitidos and filtros.get("texto"):
        partes.append(f"Búsqueda: «{filtros['texto']}»")
    if "id_curso" in admitidos and filtros.get("id_curso"):
        nombre = {c[0]: c[1] for c in listar_cursos()}.get(filtros["id_curso"])
        partes.append(f"Curso: {nombre or filtros['id_curso']}")
    if "id_comision" in admitidos and filtros.get("id_comision"):
        codigo = {c[0]: c[1] for c in listar_comisiones()}.get(filtros["id_comision"])
        partes.append(f"Comisión: {codigo or filtros['id_comision']}")
    if "localidad" in admitidos and filtros.get("localidad"):
        partes.append(f"Localidad: {filtros['localidad']}")
    if "estado" in admitidos and filtros.get("estado"):
        partes.append(f"Estado: {filtros['estado']}")
    return " · ".join(partes)


def preparar_secciones(categorias, columnas_por_categoria=None, filtros=None):
    """Consulta la base y devuelve una lista de secciones listas para escribir.

    Cada sección: {"clave", "titulo", "encabezados", "filas", "filtros"}.
    """
    if not categorias:
        raise ErrorExportacion("Marcá al menos una categoría para exportar.")
    columnas_por_categoria = columnas_por_categoria or {}
    secciones = []
    for clave in categorias:
        if clave not in CATEGORIAS_EXPORTACION:
            raise ErrorExportacion(f"Categoría desconocida: {clave}")
        try:
            titulo, encabezados, filas = obtener_datos_exportacion(
                clave, columnas_por_categoria.get(clave), filtros)
        except ValueError as error:
            raise ErrorExportacion(f"{titulo_categoria(clave)}: {error}") from error
        secciones.append({
            "clave": clave, "titulo": titulo, "encabezados": encabezados,
            "filas": [list(f) for f in filas],
            "filtros": describir_filtros(clave, filtros),
        })
    if not any(s["filas"] for s in secciones):
        raise ErrorExportacion(
            "No hay datos para exportar con la selección y los filtros elegidos.")
    return secciones


def _texto(valor):
    """Convierte un valor de la base en texto para mostrar (None -> vacío)."""
    return "" if valor is None else str(valor)


def _nombre_base(secciones, ahora):
    claves = [s["titulo"] for s in secciones]
    etiqueta = "-".join(claves) if len(claves) <= 2 else "Informe_general"
    etiqueta = re.sub(r"[^\w\-]+", "_", etiqueta, flags=re.UNICODE).strip("_")
    marca = ahora.strftime("%Y-%m-%d_%H%M")
    return f"Gimnasio_Municipal_Berisso_{etiqueta}_{marca}"


def _ruta_libre(carpeta, nombre, extension):
    """Evita pisar archivos existentes agregando (2), (3)..."""
    ruta = os.path.join(carpeta, nombre + extension)
    n = 2
    while os.path.exists(ruta):
        ruta = os.path.join(carpeta, f"{nombre} ({n}){extension}")
        n += 1
    return ruta


def _requerir(modulo, paquete):
    try:
        return __import__(modulo, fromlist=["*"])
    except ImportError as error:
        raise ErrorExportacion(
            f"Falta instalar «{paquete}» para este formato.\n"
            "Abrí una terminal en la carpeta del proyecto y ejecutá:\n"
            "    pip install -r requirements.txt") from error


# ----------------------------------------------------------------------
# CSV
# ----------------------------------------------------------------------
_NUMERICO = re.compile(r"^[+\-]?[\d\s()\-+.,]+$")


def _seguro_csv(valor):
    """Evita que Excel interprete como fórmula un texto que empieza con = + - @."""
    texto = _texto(valor)
    if texto[:1] in ("=", "@") or (texto[:1] in ("+", "-") and not _NUMERICO.match(texto)):
        return "'" + texto
    return texto


def _slug(texto):
    return re.sub(r"[^\w\-]+", "_", texto, flags=re.UNICODE).strip("_")


def _escribir_csv(secciones, carpeta, base, ahora):
    rutas = []
    for seccion in secciones:
        if len(secciones) == 1:
            nombre = base
        else:
            nombre = (f"Gimnasio_Municipal_Berisso_{_slug(seccion['titulo'])}_"
                      f"{ahora.strftime('%Y-%m-%d_%H%M')}")
        ruta = _ruta_libre(carpeta, nombre, ".csv")
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(seccion["encabezados"])
            for fila in seccion["filas"]:
                escritor.writerow([_seguro_csv(v) for v in fila])
        rutas.append(ruta)
    return rutas


# ----------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------
def _escribir_xlsx(secciones, carpeta, base, ahora):
    openpyxl = _requerir("openpyxl", "openpyxl")
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    libro = openpyxl.Workbook()
    libro.remove(libro.active)
    relleno_enc = PatternFill("solid", fgColor=AZUL_OSCURO.lstrip("#"))
    relleno_par = PatternFill("solid", fgColor="F4F8FC")
    lado = Side(style="thin", color="D5DEEA")
    borde = Border(left=lado, right=lado, top=lado, bottom=lado)
    usados = set()

    for seccion in secciones:
        nombre = re.sub(r"[\\/*?:\[\]]", " ", seccion["titulo"])[:31]
        while nombre.lower() in usados:
            nombre = nombre[:28] + "_2"
        usados.add(nombre.lower())
        hoja = libro.create_sheet(nombre)
        columnas = len(seccion["encabezados"])

        hoja["A1"] = f"{NOMBRE_APP} - {seccion['titulo']}"
        hoja["A1"].font = Font(bold=True, size=14, color=AZUL_OSCURO.lstrip("#"))
        subtitulo = f"Generado el {ahora.strftime('%d/%m/%Y %H:%M')} · {len(seccion['filas'])} registro(s)"
        if seccion["filtros"]:
            subtitulo += f" · {seccion['filtros']}"
        hoja["A2"] = subtitulo
        hoja["A2"].font = Font(italic=True, size=9, color="5B6B7F")

        fila_enc = 4
        for c, titulo in enumerate(seccion["encabezados"], start=1):
            celda = hoja.cell(row=fila_enc, column=c, value=titulo)
            celda.font = Font(bold=True, color="FFFFFF")
            celda.fill = relleno_enc
            celda.alignment = Alignment(horizontal="left", vertical="center")
            celda.border = borde
        anchos = [len(t) + 2 for t in seccion["encabezados"]]
        for i, fila in enumerate(seccion["filas"], start=1):
            for c, valor in enumerate(fila, start=1):
                celda = hoja.cell(row=fila_enc + i, column=c)
                if isinstance(valor, str):
                    celda.value = valor
                    celda.data_type = "s"      # nunca se interpreta como fórmula
                else:
                    celda.value = valor
                celda.border = borde
                celda.alignment = Alignment(vertical="top", wrap_text=False)
                if i % 2 == 0:
                    celda.fill = relleno_par
                anchos[c - 1] = max(anchos[c - 1], min(len(_texto(valor)) + 2, 48))
        for c, ancho in enumerate(anchos, start=1):
            hoja.column_dimensions[get_column_letter(c)].width = max(ancho, 8)
        hoja.freeze_panes = hoja.cell(row=fila_enc + 1, column=1)
        if seccion["filas"]:
            hoja.auto_filter.ref = (
                f"A{fila_enc}:{get_column_letter(columnas)}{fila_enc + len(seccion['filas'])}")
        hoja.page_setup.orientation = "landscape" if columnas > 6 else "portrait"
        hoja.page_setup.fitToWidth = 1
        hoja.page_setup.fitToHeight = 0
        hoja.sheet_properties.pageSetUpPr.fitToPage = True
        hoja.print_title_rows = f"{fila_enc}:{fila_enc}"

    libro.properties.title = f"{NOMBRE_APP} - {base}"
    libro.properties.creator = NOMBRE_APP
    ruta = _ruta_libre(carpeta, base, ".xlsx")
    libro.save(ruta)
    return [ruta]


# ----------------------------------------------------------------------
# Word (y Google Docs)
# ----------------------------------------------------------------------
def _escribir_docx(secciones, carpeta, base, ahora, sufijo=""):
    docx = _requerir("docx", "python-docx")
    from docx.enum.section import WD_ORIENT
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    def sombrear(celda, color):
        propiedades = celda._tc.get_or_add_tcPr()
        sombra = OxmlElement("w:shd")
        sombra.set(qn("w:val"), "clear")
        sombra.set(qn("w:color"), "auto")
        sombra.set(qn("w:fill"), color)
        propiedades.append(sombra)

    documento = docx.Document()
    estilo = documento.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(10)
    apaisado = any(len(s["encabezados"]) > 6 for s in secciones)
    seccion_doc = documento.sections[0]
    if apaisado:
        seccion_doc.orientation = WD_ORIENT.LANDSCAPE
        seccion_doc.page_width, seccion_doc.page_height = (
            seccion_doc.page_height, seccion_doc.page_width)
    for lado in ("left_margin", "right_margin"):
        setattr(seccion_doc, lado, Cm(1.6))
    seccion_doc.top_margin = Cm(1.6)
    seccion_doc.bottom_margin = Cm(1.6)

    # Pie de página con el nombre de la institución y el número de página.
    pie = seccion_doc.footer.paragraphs[0]
    pie.text = f"{NOMBRE_APP} · Página "
    pie.runs[0].font.size = Pt(8)
    corrida = pie.add_run()
    corrida.font.size = Pt(8)
    for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
        if tipo:
            elemento = OxmlElement("w:fldChar")
            elemento.set(qn("w:fldCharType"), tipo)
        else:
            elemento = OxmlElement("w:instrText")
            elemento.set(qn("xml:space"), "preserve")
            elemento.text = texto
        corrida._r.append(elemento)

    titulo = documento.add_paragraph()
    r = titulo.add_run(NOMBRE_APP.upper())
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = RGBColor.from_string(AZUL_OSCURO.lstrip("#"))
    sub = documento.add_paragraph()
    r = sub.add_run("Informe: " + ", ".join(s["titulo"] for s in secciones)
                    + f" · Generado el {ahora.strftime('%d/%m/%Y %H:%M')}")
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x5B, 0x6B, 0x7F)

    for numero, seccion in enumerate(secciones):
        if numero:
            documento.add_page_break()
        encabezado = documento.add_paragraph()
        r = encabezado.add_run(seccion["titulo"])
        r.bold = True
        r.font.size = Pt(14)
        r.font.color.rgb = RGBColor.from_string("1B5FAA")
        detalle = f"{len(seccion['filas'])} registro(s)"
        if seccion["filtros"]:
            detalle += f" · {seccion['filtros']}"
        p = documento.add_paragraph()
        r = p.add_run(detalle)
        r.italic = True
        r.font.size = Pt(9)
        if not seccion["filas"]:
            documento.add_paragraph("Sin registros para esta selección.")
            continue

        columnas = len(seccion["encabezados"])
        tabla = documento.add_table(rows=1, cols=columnas)
        tabla.style = "Table Grid"
        tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
        tamano = Pt(9 if columnas <= 8 else 8)
        for c, texto in enumerate(seccion["encabezados"]):
            celda = tabla.rows[0].cells[c]
            celda.text = ""
            corrida = celda.paragraphs[0].add_run(texto)
            corrida.bold = True
            corrida.font.size = tamano
            corrida.font.color.rgb = RGBColor(255, 255, 255)
            sombrear(celda, AZUL_OSCURO.lstrip("#"))
        # La fila de encabezado se repite en cada página.
        propiedades = tabla.rows[0]._tr.get_or_add_trPr()
        repetir = OxmlElement("w:tblHeader")
        repetir.set(qn("w:val"), "true")
        propiedades.append(repetir)
        for i, fila in enumerate(seccion["filas"]):
            celdas = tabla.add_row().cells
            for c, valor in enumerate(fila):
                celdas[c].text = ""
                corrida = celdas[c].paragraphs[0].add_run(_texto(valor))
                corrida.font.size = tamano
                if i % 2:
                    sombrear(celdas[c], "F4F8FC")

    documento.core_properties.title = f"{NOMBRE_APP} - {base}"
    documento.core_properties.author = NOMBRE_APP
    ruta = _ruta_libre(carpeta, base + sufijo, ".docx")
    documento.save(ruta)
    return [ruta]


# ----------------------------------------------------------------------
# PDF
# ----------------------------------------------------------------------
_FUENTES_TTF = (
    # (normal, negrita) de cada familia conocida; se usa la primera que exista.
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
)


def _fuentes_pdf():
    """Registra una fuente TrueType del sistema (más caracteres) o usa Helvetica."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    for normal, negrita in _FUENTES_TTF:
        if os.path.isfile(normal) and os.path.isfile(negrita):
            try:
                pdfmetrics.registerFont(TTFont("GM-Normal", normal))
                pdfmetrics.registerFont(TTFont("GM-Bold", negrita))
                return "GM-Normal", "GM-Bold"
            except Exception:
                continue
    return "Helvetica", "Helvetica-Bold"


def _escribir_pdf(secciones, carpeta, base, ahora):
    _requerir("reportlab", "reportlab")
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfgen import canvas as lienzo_pdf
    from reportlab.platypus import (
        PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    normal, negrita = _fuentes_pdf()
    apaisado = any(len(s["encabezados"]) > 6 for s in secciones)
    tamano_pagina = landscape(A4) if apaisado else A4
    ancho_util = tamano_pagina[0] - 3.2 * cm
    azul_oscuro = colors.HexColor(AZUL_OSCURO)

    estilo_titulo = ParagraphStyle("t", fontName=negrita, fontSize=17, leading=21,
                                   textColor=azul_oscuro)
    estilo_sub = ParagraphStyle("s", fontName=normal, fontSize=9, leading=12,
                                textColor=colors.HexColor("#5B6B7F"))
    estilo_seccion = ParagraphStyle("h", fontName=negrita, fontSize=13, leading=16,
                                    textColor=colors.HexColor("#1B5FAA"), spaceBefore=6)
    estilo_nota = ParagraphStyle("n", fontName=normal, fontSize=8.5, leading=11,
                                 textColor=colors.HexColor("#5B6B7F"), spaceAfter=6)

    class LienzoNumerado(lienzo_pdf.Canvas):
        """Dibuja el encabezado institucional y «Página X de Y» en cada hoja."""

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._paginas = []

        def showPage(self):
            self._paginas.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._paginas)
            for estado in self._paginas:
                self.__dict__.update(estado)
                self._decorar(total)
                super().showPage()
            super().save()

        def _decorar(self, total):
            ancho, alto = self._pagesize
            self.setFillColor(azul_oscuro)
            self.rect(0, alto - 1.0 * cm, ancho, 1.0 * cm, stroke=0, fill=1)
            self.setFillColor(colors.white)
            self.setFont(negrita, 9)
            self.drawString(1.6 * cm, alto - 0.65 * cm, NOMBRE_APP.upper())
            self.setFillColor(colors.HexColor("#5B6B7F"))
            self.setFont(normal, 8)
            self.drawString(1.6 * cm, 0.9 * cm,
                            f"Generado el {ahora.strftime('%d/%m/%Y %H:%M')}")
            self.drawRightString(ancho - 1.6 * cm, 0.9 * cm,
                                 f"Página {self._pageNumber} de {total}")

    ruta = _ruta_libre(carpeta, base, ".pdf")
    documento = SimpleDocTemplate(
        ruta, pagesize=tamano_pagina, leftMargin=1.6 * cm, rightMargin=1.6 * cm,
        topMargin=1.9 * cm, bottomMargin=1.6 * cm, title=f"{NOMBRE_APP} - {base}",
        author=NOMBRE_APP)

    historia = [
        Paragraph(escape(NOMBRE_APP), estilo_titulo),
        Paragraph("Informe: " + escape(", ".join(s["titulo"] for s in secciones)),
                  estilo_sub),
        Spacer(1, 0.4 * cm),
    ]
    for numero, seccion in enumerate(secciones):
        if numero:
            historia.append(PageBreak())
        historia.append(Paragraph(escape(seccion["titulo"]), estilo_seccion))
        detalle = f"{len(seccion['filas'])} registro(s)"
        if seccion["filtros"]:
            detalle += " · " + seccion["filtros"]
        historia.append(Paragraph(escape(detalle), estilo_nota))
        if not seccion["filas"]:
            historia.append(Paragraph("Sin registros para esta selección.", estilo_sub))
            continue

        columnas = len(seccion["encabezados"])
        tam = 8 if columnas <= 8 else 7
        e_celda = ParagraphStyle("c", fontName=normal, fontSize=tam, leading=tam + 2)
        e_enc = ParagraphStyle("e", fontName=negrita, fontSize=tam, leading=tam + 2,
                               textColor=colors.white)
        datos = [[Paragraph(escape(t), e_enc) for t in seccion["encabezados"]]]
        for fila in seccion["filas"]:
            datos.append([Paragraph(escape(_texto(v)), e_celda) for v in fila])

        # Ancho de cada columna proporcional a su contenido (con mínimos y máximos).
        pesos = []
        for c, titulo in enumerate(seccion["encabezados"]):
            largo = max([len(titulo)] + [len(_texto(f[c])) for f in seccion["filas"][:200]])
            pesos.append(min(max(largo, 4), 34))
        total_pesos = sum(pesos)
        anchos = [ancho_util * p / total_pesos for p in pesos]

        tabla = Table(datos, colWidths=anchos, repeatRows=1)
        estilo = [
            ("BACKGROUND", (0, 0), (-1, 0), azul_oscuro),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DEEA")),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]
        for i in range(2, len(datos), 2):
            estilo.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F4F8FC")))
        tabla.setStyle(TableStyle(estilo))
        historia.append(tabla)

    documento.build(historia, canvasmaker=LienzoNumerado)
    return [ruta]


# ----------------------------------------------------------------------
# Función principal
# ----------------------------------------------------------------------
def exportar(categorias, formatos, carpeta, columnas_por_categoria=None,
             filtros=None, ahora=None):
    """Genera los archivos pedidos y devuelve la lista de rutas creadas.

    categorias:            claves de CATEGORIAS_EXPORTACION.
    formatos:              claves de FORMATOS (pdf, docx, xlsx, csv, gdocs).
    carpeta:               carpeta de destino (debe existir).
    columnas_por_categoria {categoria: [claves de columna]} (por defecto, todas).
    filtros:               {"texto", "id_curso", "id_comision", "localidad", "estado"}.
    """
    if not formatos:
        raise ErrorExportacion("Marcá al menos un formato de exportación.")
    for formato in formatos:
        if formato not in FORMATOS:
            raise ErrorExportacion(f"Formato desconocido: {formato}")
    if not carpeta or not os.path.isdir(carpeta):
        raise ErrorExportacion("La carpeta de destino no existe.")

    ahora = ahora or datetime.now()
    secciones = preparar_secciones(categorias, columnas_por_categoria, filtros)
    base = _nombre_base(secciones, ahora)
    escritores = {
        "pdf": _escribir_pdf,
        "docx": _escribir_docx,
        "xlsx": _escribir_xlsx,
        "csv": _escribir_csv,
        "gdocs": lambda s, c, b, a: _escribir_docx(s, c, b, a, sufijo="_GoogleDocs"),
    }
    rutas = []
    try:
        for formato in formatos:
            rutas += escritores[formato](secciones, carpeta, base, ahora)
    except PermissionError as error:
        raise ErrorExportacion(
            "No se pudo guardar el archivo. ¿Está abierto en otro programa o la "
            "carpeta no permite escribir?") from error
    except OSError as error:
        raise ErrorExportacion(f"No se pudo guardar el archivo: {error}") from error
    return rutas
