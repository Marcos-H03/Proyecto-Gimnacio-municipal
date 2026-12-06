"""Genera los íconos PNG de la interfaz (recursos/iconos/).

Uso (solo si querés regenerar los íconos; requiere Pillow):
    python herramientas/generar_iconos.py

Los PNG ya vienen incluidos en el proyecto: la aplicación NO necesita Pillow
para ejecutarse. Todos los íconos están dibujados desde cero (no se usan
imágenes de terceros).
"""

import math
import os

from PIL import Image, ImageDraw

BASE = 256            # lienzo de trabajo (se reduce luego con suavizado)
SUPER = 2             # sobremuestreo para bordes suaves
COLORES = {"blanco": "#FFFFFF", "azul": "#1B5FAA"}
TAMANOS = (16, 20, 24, 32, 48, 64)
SALIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "recursos", "iconos")


def _lienzo():
    imagen = Image.new("RGBA", (BASE * SUPER, BASE * SUPER), (0, 0, 0, 0))
    return imagen, ImageDraw.Draw(imagen)


def _s(valor):
    """Escala un valor o una lista de valores al lienzo sobremuestreado."""
    if isinstance(valor, (list, tuple)):
        return [_s(v) if not isinstance(v, (list, tuple)) else tuple(_s(x) for x in v)
                for v in valor]
    return valor * SUPER


def _recorte(d, caja):
    """Deja transparente (recorta) una zona del dibujo."""
    d.rectangle([_s(c) for c in caja], fill=(0, 0, 0, 0))


# ----------------------------------------------------------------------
# Dibujo de cada ícono (coordenadas sobre un lienzo de 256 x 256)
# ----------------------------------------------------------------------
def edificio(d, c):
    """Municipalidad: frontón, columnas y escalinata."""
    d.polygon(_s([(128, 20), (236, 84), (20, 84)]), fill=c)
    d.rounded_rectangle(_s([34, 94, 222, 112]), radius=_s(4), fill=c)
    for x in (52, 98, 134, 180):
        d.rounded_rectangle(_s([x, 122, x + 26, 196]), radius=_s(5), fill=c)
    d.rounded_rectangle(_s([30, 204, 226, 220]), radius=_s(4), fill=c)
    d.rounded_rectangle(_s([16, 226, 240, 244]), radius=_s(4), fill=c)
    # Ventana circular (escudo) en el frontón.
    d.ellipse(_s([108, 50, 148, 90]), fill=(0, 0, 0, 0))
    d.ellipse(_s([118, 60, 138, 80]), fill=c)


def inicio(d, c):
    d.polygon(_s([(128, 24), (240, 126), (206, 126), (206, 228), (50, 228),
                  (50, 126), (16, 126)]), fill=c)
    d.rounded_rectangle(_s([104, 150, 152, 228]), radius=_s(8), fill=(0, 0, 0, 0))


def cursos(d, c):
    """Libro abierto."""
    d.polygon(_s([(22, 56), (116, 76), (116, 220), (22, 198)]), fill=c)
    d.polygon(_s([(234, 56), (140, 76), (140, 220), (234, 198)]), fill=c)
    d.rectangle(_s([116, 76, 140, 220]), fill=(0, 0, 0, 0))


def comisiones(d, c):
    """Cuatro bloques: grupos / comisiones."""
    for x, y in ((26, 26), (142, 26), (26, 142), (142, 142)):
        d.rounded_rectangle(_s([x, y, x + 88, y + 88]), radius=_s(20), fill=c)


def personas(d, c):
    d.ellipse(_s([84, 28, 172, 116]), fill=c)
    d.pieslice(_s([44, 138, 212, 306]), 180, 360, fill=c)
    d.rectangle(_s([44, 222, 212, 256]), fill=(0, 0, 0, 0))


def inscripciones(d, c):
    """Planilla con tilde."""
    d.rounded_rectangle(_s([44, 40, 212, 236]), radius=_s(22), outline=c, width=_s(16))
    d.rounded_rectangle(_s([88, 20, 168, 66]), radius=_s(12), fill=c)
    d.line(_s([(88, 148), (118, 178), (172, 112)]), fill=c, width=_s(18), joint="curve")
    for p in ((88, 148), (172, 112)):
        d.ellipse(_s([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9]), fill=c)


def seleccion(d, c):
    """Dado: sorteo / selección."""
    d.rounded_rectangle(_s([30, 30, 226, 226]), radius=_s(36), outline=c, width=_s(16))
    for x, y in ((88, 88), (168, 88), (128, 128), (88, 168), (168, 168)):
        d.ellipse(_s([x - 15, y - 15, x + 15, y + 15]), fill=c)


def listados(d, c):
    for y in (68, 128, 188):
        d.ellipse(_s([28, y - 13, 54, y + 13]), fill=c)
        d.rounded_rectangle(_s([76, y - 10, 232, y + 10]), radius=_s(10), fill=c)


def exportar(d, c):
    """Flecha hacia una bandeja: guardar / exportar."""
    d.line(_s([(46, 160), (46, 222), (210, 222), (210, 160)]), fill=c,
           width=_s(18), joint="curve")
    d.rounded_rectangle(_s([119, 30, 137, 150]), radius=_s(8), fill=c)
    d.polygon(_s([(128, 182), (72, 122), (184, 122)]), fill=c)


def acerca(d, c):
    d.ellipse(_s([24, 24, 232, 232]), outline=c, width=_s(16))
    d.ellipse(_s([114, 62, 142, 90]), fill=c)
    d.rounded_rectangle(_s([114, 108, 142, 188]), radius=_s(10), fill=c)


def buscar(d, c):
    d.ellipse(_s([28, 28, 168, 168]), outline=c, width=_s(20))
    d.line(_s([(150, 150), (222, 222)]), fill=c, width=_s(26))
    for p in ((222, 222),):
        d.ellipse(_s([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13]), fill=c)


def actualizar(d, c):
    caja = _s([34, 34, 222, 222])
    d.arc(caja, 35, 320, fill=c, width=_s(22))
    ang = math.radians(320)
    cx = cy = 128
    r = 94
    fin = (cx + r * math.cos(ang), cy + r * math.sin(ang))
    tangente = (-math.sin(ang), math.cos(ang))
    normal = (math.cos(ang), math.sin(ang))
    punta = (fin[0] + tangente[0] * 46, fin[1] + tangente[1] * 46)
    a = (fin[0] + normal[0] * 40, fin[1] + normal[1] * 40)
    b = (fin[0] - normal[0] * 40, fin[1] - normal[1] * 40)
    d.polygon(_s([punta, a, b]), fill=c)


def limpiar(d, c):
    d.line(_s([(54, 54), (202, 202)]), fill=c, width=_s(26))
    d.line(_s([(202, 54), (54, 202)]), fill=c, width=_s(26))
    for p in ((54, 54), (202, 202), (202, 54), (54, 202)):
        d.ellipse(_s([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13]), fill=c)


def agregar(d, c):
    d.rounded_rectangle(_s([112, 36, 144, 220]), radius=_s(14), fill=c)
    d.rounded_rectangle(_s([36, 112, 220, 144]), radius=_s(14), fill=c)


ICONOS = {
    "edificio": edificio, "inicio": inicio, "cursos": cursos,
    "comisiones": comisiones, "personas": personas,
    "inscripciones": inscripciones, "seleccion": seleccion,
    "listados": listados, "exportar": exportar, "acerca": acerca,
    "buscar": buscar, "actualizar": actualizar, "limpiar": limpiar,
    "agregar": agregar,
}


def generar():
    os.makedirs(SALIDA, exist_ok=True)
    total = 0
    for nombre, dibujar in ICONOS.items():
        for color_nombre, color in COLORES.items():
            imagen, d = _lienzo()
            dibujar(d, color)
            for tam in TAMANOS:
                reducida = imagen.resize((tam, tam), Image.LANCZOS)
                reducida.save(os.path.join(SALIDA, f"{nombre}_{color_nombre}_{tam}.png"),
                              optimize=True)
                total += 1
    print(f"Íconos generados: {total} archivos en {SALIDA}")


if __name__ == "__main__":
    generar()
