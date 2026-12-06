"""Colores, fuentes y constantes generales del proyecto Gimnasio Municipal.

Identidad visual institucional de Berisso: azul institucional como color
principal, azul oscuro para encabezados y navegación, fondos claros y colores
de estado para identificar la información relevante.
"""

import os
import sys

# ----------------------------------------------------------------------
# Datos generales
# ----------------------------------------------------------------------
NOMBRE_APP = "Gimnasio Municipal de Berisso"
SUBTITULO_APP = "Sistema de gestión e inscripción a cursos"
VERSION = "3"

# Carpeta del proyecto y de los recursos visuales (íconos PNG).
CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
CARPETA_ICONOS = os.path.join(CARPETA_PROYECTO, "recursos", "iconos")

# ----------------------------------------------------------------------
# Paleta institucional
# ----------------------------------------------------------------------
AZUL_INSTITUCIONAL = "#1B5FAA"          # Azul principal (botones, acentos)
AZUL_INSTITUCIONAL_HOVER = "#144B8A"    # Azul principal al pasar el mouse
AZUL_OSCURO = "#0B2E59"                 # Encabezado, navegación, destacados
AZUL_OSCURO_HOVER = "#154479"           # Hover sobre elementos oscuros
AZUL_CLARO = "#E6EEF8"                  # Fondos suaves y filas alternadas
AZUL_MEDIO = "#3F7CC4"                  # Detalles secundarios

BLANCO = "#FFFFFF"
GRIS_FONDO = "#F3F6FA"                  # Fondo general de la aplicación
GRIS_BORDE = "#D5DEEA"                  # Separaciones y bordes
GRIS_SUAVE = "#8A97A8"                  # Elementos secundarios
GRIS_TEXTO = "#5B6B7F"                  # Texto secundario
TEXTO = "#1B2A3B"                       # Texto principal

# Colores de estado (siempre acompañados por un texto, nunca solo color).
COLOR_SELECCIONADO = "#1E8E4E"          # Verde: persona seleccionada
COLOR_EN_ESPERA = "#B26A00"             # Ámbar: lista de espera
COLOR_PENDIENTE = "#1F7FB8"             # Celeste: pendiente de selección
COLOR_PELIGRO_BASE = "#B3261E"          # Rojo: acciones destructivas / error

# ----------------------------------------------------------------------
# Nombres históricos usados por los módulos del proyecto (se conservan para
# mantener la compatibilidad entre módulos).
# ----------------------------------------------------------------------
color_fondo = GRIS_FONDO
color_boton = AZUL_INSTITUCIONAL
color_boton_hover = AZUL_INSTITUCIONAL_HOVER
color_boton_texto = BLANCO
color_boton_texto_hover = BLANCO
color_boton_texto_disabled = "#B9C6D8"
color_boton_texto_hover_disabled = "#B9C6D8"

color_boton_activo = AZUL_OSCURO
color_boton_inactivo = AZUL_CLARO
color_boton_texto_activo = BLANCO
color_boton_texto_inactivo = TEXTO
color_boton_texto_hover_activo = BLANCO
color_boton_texto_hover_inactivo = TEXTO
color_boton_texto_disabled_activo = "#B9C6D8"
color_boton_texto_disabled_inactivo = GRIS_SUAVE
color_boton_texto_hover_disabled_activo = "#B9C6D8"
color_boton_texto_hover_disabled_inactivo = GRIS_SUAVE
color_boton_texto_activo_hover = BLANCO

color_panel_fondo = AZUL_CLARO
color_panel_borde = GRIS_BORDE
color_panel_derecha = BLANCO
color_panel_izquierda = AZUL_OSCURO
color_panel_superior = AZUL_OSCURO
color_estilo = BLANCO
color_texto = TEXTO
color_texto_secundario = GRIS_TEXTO

# ----------------------------------------------------------------------
# Fuentes (se elige la tipografía más legible de cada sistema operativo)
# ----------------------------------------------------------------------
if sys.platform.startswith("win"):
    FAMILIA = "Segoe UI"
elif sys.platform == "darwin":
    FAMILIA = "Helvetica Neue"
else:
    FAMILIA = "DejaVu Sans"

default_font = (FAMILIA, 11)
alert_font = (FAMILIA, 11, "bold")
result_font = (FAMILIA, 11, "italic")
loading_font = (FAMILIA, 11, "bold")
fuentes_titulo = (FAMILIA, 16, "bold")

# Alias claros utilizados por los módulos del proyecto.
fuente_titulo = fuentes_titulo
fuente_normal = default_font
fuente_boton = default_font
fuente_alerta = alert_font
fuente_resultado = result_font
fuente_cargando = loading_font

COLOR_FONDO = color_fondo
COLOR_PRIMARIO = color_boton
COLOR_PRIMARIO_HOVER = color_boton_hover
COLOR_TEXTO = color_texto
