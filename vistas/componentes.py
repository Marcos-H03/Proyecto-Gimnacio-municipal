"""Componentes reutilizables de la interfaz gráfica (identidad institucional azul)."""

import os
import tkinter as tk
from tkinter import ttk

from config import (
    AZUL_CLARO, AZUL_OSCURO, AZUL_OSCURO_HOVER, BLANCO, CARPETA_ICONOS,
    COLOR_EN_ESPERA, COLOR_PELIGRO_BASE, COLOR_PENDIENTE, COLOR_SELECCIONADO,
    FAMILIA, GRIS_BORDE, GRIS_FONDO, GRIS_SUAVE, GRIS_TEXTO, TEXTO,
    color_boton, color_boton_hover, color_boton_activo, color_boton_texto,
    color_fondo, color_panel_borde, color_panel_derecha, color_panel_fondo,
    color_texto, default_font, result_font,
)

# Colores de estado y de acciones (nombres históricos, se conservan).
COLOR_OK = COLOR_SELECCIONADO
COLOR_ERROR = COLOR_PELIGRO_BASE
COLOR_PELIGRO = COLOR_PELIGRO_BASE
COLOR_PELIGRO_HOVER = "#8E1F19"
COLOR_NEUTRO = "#6B7A8F"
COLOR_NEUTRO_HOVER = "#55647A"

# Color de texto según el estado de una inscripción.
COLOR_POR_ESTADO = {
    "Seleccionado": COLOR_SELECCIONADO,
    "En espera": COLOR_EN_ESPERA,
    "Pendiente": COLOR_PENDIENTE,
}

# Fuentes derivadas de la tipografía del sistema.
FUENTE_TITULO_PAGINA = (FAMILIA, 15, "bold")
FUENTE_SUBTITULO = (FAMILIA, 12, "bold")
FUENTE_PEQUENA = (FAMILIA, 9)

# ----------------------------------------------------------------------
# Íconos
# ----------------------------------------------------------------------
_cache_iconos = {}


def cargar_icono(nombre, color="blanco", tam=20):
    """Devuelve un PhotoImage del ícono (o None si el archivo no existe).

    Los PNG viven en recursos/iconos y Tk los lee sin librerías externas.
    Se guardan en una caché para que Tkinter no los descarte de la memoria.
    """
    clave = (id(tk._default_root), nombre, color, tam)   # un juego por ventana
    if clave not in _cache_iconos:
        ruta = os.path.join(CARPETA_ICONOS, f"{nombre}_{color}_{tam}.png")
        try:
            _cache_iconos[clave] = tk.PhotoImage(file=ruta)
        except tk.TclError:
            _cache_iconos[clave] = None
    return _cache_iconos[clave]


# ----------------------------------------------------------------------
# Botones, tablas y avisos
# ----------------------------------------------------------------------
def crear_boton(padre, texto, comando, color=None, color_hover=None,
                fuente=None, icono=None, **opciones):
    """Botón plano con colores institucionales y efecto al pasar el mouse."""
    color = color or color_boton
    color_hover = color_hover or color_boton_hover
    opciones.setdefault("padx", 14)
    opciones.setdefault("pady", 6)
    if icono:
        imagen = cargar_icono(icono, "blanco", 16)
        if imagen is not None:
            opciones.update(image=imagen, compound="left")
    boton = tk.Button(
        padre, text=texto, command=comando, bg=color, fg=color_boton_texto,
        activebackground=color_hover, activeforeground=color_boton_texto,
        font=fuente or default_font, relief="flat", bd=0, cursor="hand2",
        **opciones
    )
    if icono and boton.cget("image"):
        boton.image = cargar_icono(icono, "blanco", 16)   # evita que se descarte
    boton.bind("<Enter>", lambda _e: boton.config(bg=color_hover))
    boton.bind("<Leave>", lambda _e: boton.config(bg=color))
    return boton


def crear_tabla(padre, columnas, altura=10):
    """Tabla con barras de desplazamiento y filas alternadas."""
    marco = ttk.Frame(padre)
    tabla = ttk.Treeview(
        marco, columns=[c[0] for c in columnas], show="headings",
        height=altura, selectmode="browse"
    )
    for clave, titulo, ancho in columnas:
        tabla.heading(clave, text=titulo)
        tabla.column(clave, width=ancho, anchor="w")
    barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    barra_h = ttk.Scrollbar(marco, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=barra.set, xscrollcommand=barra_h.set)
    marco.rowconfigure(0, weight=1)
    marco.columnconfigure(0, weight=1)
    tabla.grid(row=0, column=0, sticky="nsew")
    barra.grid(row=0, column=1, sticky="ns")
    barra_h.grid(row=1, column=0, sticky="ew")
    # Filas alternadas (solo fondo) y colores de estado (solo texto).
    tabla.tag_configure("impar", background="#F4F8FC")
    for estado, color in COLOR_POR_ESTADO.items():
        tabla.tag_configure(estado, foreground=color)
    tabla.tag_configure("seleccionado", foreground=COLOR_SELECCIONADO)
    return marco, tabla


def llenar_tabla(tabla, filas, etiqueta=None):
    """Reemplaza el contenido de la tabla. La primera columna es el id de fila."""
    tabla.delete(*tabla.get_children())
    for posicion, fila in enumerate(filas):
        tags = []
        if etiqueta:
            marca = etiqueta(fila)
            if marca:
                tags.append(marca)
        if posicion % 2:
            tags.append("impar")
        tabla.insert("", "end", iid=str(fila[0]), values=fila, tags=tuple(tags))


def id_seleccionado(tabla):
    elegido = tabla.selection()
    return int(elegido[0]) if elegido else None


def aviso(titulo, texto):
    from tkinter import messagebox
    messagebox.showwarning(titulo, texto)


def configurar_estilos(ventana):
    """Define el aspecto de todos los widgets ttk."""
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    estilo.configure("TFrame", background=color_fondo)
    estilo.configure("Superficie.TFrame", background=BLANCO)
    estilo.configure("TLabel", background=color_fondo, foreground=color_texto,
                     font=default_font)
    estilo.configure("Superficie.TLabel", background=BLANCO)
    estilo.configure("Secundario.TLabel", foreground=GRIS_TEXTO)
    estilo.configure("TLabelframe", background=color_fondo,
                     bordercolor=GRIS_BORDE, relief="solid", borderwidth=1)
    estilo.configure("TLabelframe.Label", background=color_fondo,
                     foreground=color_boton_activo, font=FUENTE_SUBTITULO)
    estilo.configure("Treeview", font=(FAMILIA, 10), rowheight=28,
                     background=color_panel_derecha,
                     fieldbackground=color_panel_derecha,
                     foreground=color_texto, bordercolor=GRIS_BORDE,
                     borderwidth=1)
    estilo.configure("Treeview.Heading", font=(FAMILIA, 10, "bold"),
                     background=AZUL_OSCURO, foreground=BLANCO,
                     padding=7, relief="flat")
    estilo.map("Treeview.Heading", background=[("active", AZUL_OSCURO_HOVER)])
    estilo.map("Treeview", background=[("selected", color_boton)],
               foreground=[("selected", color_boton_texto)])
    estilo.configure("TEntry", fieldbackground=BLANCO, foreground=color_texto,
                     bordercolor=GRIS_BORDE, lightcolor=GRIS_BORDE,
                     darkcolor=GRIS_BORDE, padding=6)
    estilo.map("TEntry", bordercolor=[("focus", color_boton)],
               lightcolor=[("focus", color_boton)],
               darkcolor=[("focus", color_boton)])
    estilo.configure("TCombobox", fieldbackground=BLANCO, background=AZUL_CLARO,
                     foreground=color_texto, arrowcolor=color_boton_activo,
                     bordercolor=GRIS_BORDE, lightcolor=GRIS_BORDE,
                     darkcolor=GRIS_BORDE, padding=5)
    estilo.map("TCombobox", fieldbackground=[("readonly", BLANCO)],
               bordercolor=[("focus", color_boton)])
    estilo.configure("TSpinbox", fieldbackground=BLANCO, bordercolor=GRIS_BORDE,
                     padding=5, arrowcolor=color_boton_activo)
    estilo.configure("TCheckbutton", background=color_fondo, foreground=color_texto,
                     font=default_font)
    estilo.configure("Superficie.TCheckbutton", background=BLANCO)
    estilo.map("TCheckbutton", background=[("active", color_fondo)])
    estilo.configure("TRadiobutton", background=color_fondo, foreground=color_texto,
                     font=default_font)
    estilo.configure("TNotebook", background=color_fondo, bordercolor=GRIS_BORDE)
    estilo.configure("TNotebook.Tab", background=AZUL_CLARO, foreground=color_texto,
                     padding=(14, 7), font=(FAMILIA, 10, "bold"))
    estilo.map("TNotebook.Tab",
               background=[("selected", color_boton)],
               foreground=[("selected", BLANCO)])
    estilo.configure("TSeparator", background=GRIS_BORDE)
    estilo.configure("TScrollbar", background=AZUL_CLARO, troughcolor=GRIS_FONDO,
                     bordercolor=GRIS_BORDE, arrowcolor=color_boton_activo)
    estilo.configure("Horizontal.TProgressbar", background=color_boton,
                     troughcolor=AZUL_CLARO)
    ventana.option_add("*TCombobox*Listbox.font", default_font)
    ventana.option_add("*TCombobox*Listbox.selectBackground", color_boton)


def crear_tarjeta(padre, titulo, valor, color, nota=None):
    """Tarjeta estadística con franja de color. Retorna (marco, etiqueta_valor)."""
    marco = tk.Frame(padre, bg=BLANCO, highlightthickness=1,
                     highlightbackground=GRIS_BORDE)
    tk.Frame(marco, bg=color, width=6).pack(side="left", fill="y")
    cuerpo = tk.Frame(marco, bg=BLANCO, padx=14, pady=10)
    cuerpo.pack(side="left", fill="both", expand=True)
    tk.Label(cuerpo, text=titulo, bg=BLANCO, fg=GRIS_TEXTO,
             font=(FAMILIA, 10, "bold"), anchor="w").pack(fill="x")
    etiqueta = tk.Label(cuerpo, text=str(valor), bg=BLANCO, fg=color,
                        font=(FAMILIA, 24, "bold"), anchor="w")
    etiqueta.pack(fill="x")
    if nota:
        tk.Label(cuerpo, text=nota, bg=BLANCO, fg=GRIS_SUAVE,
                 font=FUENTE_PEQUENA, anchor="w").pack(fill="x")
    return marco, etiqueta


class PaginaBase(ttk.Frame):
    """Estructura común de las pantallas de gestión.

    Cada pantalla tiene una barra de título (con su ícono), un área de
    contenido y una línea de mensajes. La navegación se hace desde el panel
    lateral, que aparece al entrar a una sección.
    """

    titulo = ""
    icono = None

    def __init__(self, padre, app):
        super().__init__(padre)
        self.app = app
        barra = tk.Frame(self, bg=BLANCO, highlightthickness=1,
                         highlightbackground=GRIS_BORDE)
        barra.pack(fill="x")
        if self.icono:
            imagen = cargar_icono(self.icono, "azul", 32)
            if imagen is not None:
                tk.Label(barra, image=imagen, bg=BLANCO).pack(
                    side="left", padx=(16, 8), pady=10)
        tk.Label(barra, text=self.titulo, bg=BLANCO, fg=AZUL_OSCURO,
                 font=FUENTE_TITULO_PAGINA).pack(side="left", pady=10)
        self.lbl_mensaje = tk.Label(
            self, text="", anchor="w", bg=color_fondo, font=result_font
        )
        self.lbl_mensaje.pack(side="bottom", fill="x", padx=16, pady=(0, 8))
        cuerpo = ttk.Frame(self, padding=(16, 14))
        cuerpo.pack(fill="both", expand=True)
        self.construir(cuerpo)

    def construir(self, cuerpo):
        raise NotImplementedError

    def al_mostrar(self):
        pass

    def mensaje(self, texto, error=False):
        self.lbl_mensaje.config(text=texto, fg=COLOR_ERROR if error else COLOR_OK)
