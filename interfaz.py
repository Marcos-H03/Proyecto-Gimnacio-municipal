"""Construcción de la ventana principal y navegación entre vistas."""

import tkinter as tk
from tkinter import ttk

from config import (
    AZUL_INSTITUCIONAL, AZUL_OSCURO, AZUL_OSCURO_HOVER, BLANCO, FAMILIA,
    NOMBRE_APP, SUBTITULO_APP, color_fondo,
)
from vistas.componentes import cargar_icono, configurar_estilos
from vistas.inicio import PaginaInicio
from vistas.cursos import PaginaCursos
from vistas.comisiones import PaginaComisiones
from vistas.personas import PaginaPersonas
from vistas.inscripciones import PaginaInscripciones
from vistas.seleccion import PaginaSeleccion
from vistas.listados import PaginaListados
from vistas.opciones import PaginaOpciones
from vistas.acerca import PaginaAcerca

# (clave, etiqueta del menú, ícono, clase de la pantalla), en orden de menú.
SECCIONES = (
    ("inicio", "Inicio", "inicio", PaginaInicio),
    ("cursos", "Cursos", "cursos", PaginaCursos),
    ("comisiones", "Comisiones", "comisiones", PaginaComisiones),
    ("personas", "Personas", "personas", PaginaPersonas),
    ("inscripciones", "Inscripciones", "inscripciones", PaginaInscripciones),
    ("seleccion", "Selección", "seleccion", PaginaSeleccion),
    ("listados", "Listados", "listados", PaginaListados),
    ("opciones", "Exportar", "exportar", PaginaOpciones),
    ("acerca", "Acerca de", "acerca", PaginaAcerca),
)


class Aplicacion(tk.Tk):
    """Ventana raíz, panel lateral de navegación y contenedor de pantallas."""

    def __init__(self):
        super().__init__()
        self.title(f"{NOMBRE_APP} - Sistema de Inscripciones")
        self.geometry("1180x740")
        self.minsize(1000, 640)
        self.configure(bg=color_fondo)
        configurar_estilos(self)

        # Filtros de la pantalla Personas: la exportación puede respetarlos.
        self.filtros_personas = {}
        self.preseleccion_exportacion = None
        self.actual = None
        self._con_menu = True          # se ajusta en la primera llamada a mostrar()

        # ---------- encabezado institucional ----------
        cabecera = tk.Frame(self, bg=AZUL_OSCURO, height=66)
        cabecera.pack(fill="x")
        cabecera.pack_propagate(False)
        edificio = cargar_icono("edificio", "blanco", 48)
        if edificio is not None:
            tk.Label(cabecera, image=edificio, bg=AZUL_OSCURO).pack(
                side="left", padx=(20, 12), pady=8)
        textos = tk.Frame(cabecera, bg=AZUL_OSCURO)
        textos.pack(side="left", pady=8)
        tk.Label(textos, text=NOMBRE_APP.upper(), bg=AZUL_OSCURO, fg=BLANCO,
                 font=(FAMILIA, 15, "bold"), anchor="w").pack(fill="x")
        tk.Label(textos, text=SUBTITULO_APP, bg=AZUL_OSCURO, fg="#B9CCE6",
                 font=(FAMILIA, 9), anchor="w").pack(fill="x")
        tk.Frame(self, bg=AZUL_INSTITUCIONAL, height=3).pack(fill="x")

        principal = ttk.Frame(self)
        principal.pack(fill="both", expand=True)
        principal.rowconfigure(0, weight=1)
        principal.columnconfigure(1, weight=1)

        # ---------- panel lateral: solo visible dentro de una sección ----------
        self.menu = tk.Frame(principal, bg=AZUL_OSCURO, width=214, padx=10, pady=14)
        self.menu.grid(row=0, column=0, sticky="ns")
        self.menu.grid_propagate(False)
        tk.Label(self.menu, text="NAVEGACIÓN", bg=AZUL_OSCURO, fg="#8FB0DC",
                 font=(FAMILIA, 9, "bold")).pack(anchor="w", padx=8, pady=(2, 10))

        self.botones_menu = {}
        for clave, etiqueta, icono, _clase in SECCIONES:
            self.botones_menu[clave] = self._crear_item_menu(clave, etiqueta, icono)

        # ---------- contenedor de pantallas (una sola instancia de cada una) ----------
        self.contenedor = ttk.Frame(principal)
        self.contenedor.grid(row=0, column=1, sticky="nsew")
        self.contenedor.rowconfigure(0, weight=1)
        self.contenedor.columnconfigure(0, weight=1)

        self.paginas = {}
        for clave, _etiqueta, _icono, clase in SECCIONES:
            pagina = clase(self.contenedor, self)
            self.paginas[clave] = pagina

        self._principal = principal
        # La aplicación comienza en Inicio, sin el panel lateral.
        self.mostrar("inicio")

    def _crear_item_menu(self, clave, etiqueta, icono):
        imagen = cargar_icono(icono, "blanco", 24)
        boton = tk.Button(
            self.menu, text="  " + etiqueta, image=imagen, compound="left",
            anchor="w", bg=AZUL_OSCURO, fg=BLANCO, activebackground=AZUL_INSTITUCIONAL,
            activeforeground=BLANCO, relief="flat", bd=0, cursor="hand2",
            font=(FAMILIA, 11, "bold"), padx=12, pady=9,
            command=lambda c=clave: self.mostrar(c),
        )
        boton.image = imagen                  # evita que Tkinter descarte el ícono
        boton.pack(fill="x", pady=2)
        boton.bind("<Enter>", lambda _e, b=boton, c=clave: self._resaltar(b, c, True))
        boton.bind("<Leave>", lambda _e, b=boton, c=clave: self._resaltar(b, c, False))
        return boton

    def _resaltar(self, boton, clave, encima):
        if clave == self.actual:
            return
        boton.config(bg=AZUL_OSCURO_HOVER if encima else AZUL_OSCURO)

    def mostrar(self, clave):
        """Muestra una pantalla y adapta la distribución según la sección.

        En Inicio el panel lateral permanece oculto; al entrar a cualquier
        sección aparece, y al volver a Inicio se oculta nuevamente.
        """
        if clave not in self.paginas:
            return
        pagina = self.paginas[clave]

        # El panel lateral solo se acomoda cuando realmente cambia (Inicio <-> sección).
        con_menu = clave != "inicio"
        if con_menu != self._con_menu:
            if con_menu:
                self.menu.grid(row=0, column=0, sticky="ns")
                self.contenedor.grid(row=0, column=1, columnspan=1, sticky="nsew")
            else:
                self.menu.grid_remove()
                self.contenedor.grid(row=0, column=0, columnspan=2, sticky="nsew")
            self._con_menu = con_menu

        # Solo la pantalla activa participa del dibujo: las demás se quitan del
        # diseño (siguen existiendo, así que no hay pantallas duplicadas).
        for k, otra in self.paginas.items():
            if k != clave and otra.winfo_manager():
                otra.grid_remove()
        pagina.grid(row=0, column=0, sticky="nsew")

        self.actual = clave
        for k, boton in self.botones_menu.items():
            boton.config(bg=AZUL_INSTITUCIONAL if k == clave else AZUL_OSCURO)

        if hasattr(pagina, "al_mostrar"):
            pagina.al_mostrar()
        pagina.tkraise()


def crear_ventana_principal():
    app = Aplicacion()
    app.mainloop()
