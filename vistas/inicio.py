"""Pantalla de inicio: panel de control con estadísticas reales de SQLite."""

import tkinter as tk
from tkinter import ttk

from config import (
    AZUL_INSTITUCIONAL, AZUL_MEDIO, AZUL_OSCURO, BLANCO, COLOR_EN_ESPERA,
    COLOR_PENDIENTE, COLOR_SELECCIONADO, FAMILIA, GRIS_BORDE, GRIS_TEXTO,
    NOMBRE_APP, SUBTITULO_APP,
)
from operaciones import obtener_estadisticas, obtener_resumen_comisiones
from vistas.componentes import (
    cargar_icono, crear_boton, crear_tabla, crear_tarjeta, llenar_tabla,
)

# Intervalo (ms) de actualización automática mientras Inicio está visible.
INTERVALO_ACTUALIZACION = 5000

ACCESOS = (
    ("cursos", "Cursos", "cursos"),
    ("comisiones", "Comisiones", "comisiones"),
    ("personas", "Personas", "personas"),
    ("inscripciones", "Inscripciones", "inscripciones"),
    ("seleccion", "Selección", "seleccion"),
    ("listados", "Listados", "listados"),
    ("opciones", "Exportar", "exportar"),
    ("acerca", "Acerca de", "acerca"),
)

# (clave de estadística, título, color, nota)
TARJETAS = (
    ("cursos", "Cursos", AZUL_INSTITUCIONAL, "Disciplinas cargadas"),
    ("comisiones", "Comisiones", AZUL_INSTITUCIONAL, "Grupos de cursada"),
    ("personas", "Personas registradas", AZUL_INSTITUCIONAL, "Con inscripción vigente"),
    ("inscriptos", "Inscripciones", AZUL_INSTITUCIONAL, "Total de inscripciones"),
    ("seleccionados", "Seleccionadas", COLOR_SELECCIONADO, "Personas con lugar asignado"),
    ("en_espera", "En lista de espera", COLOR_EN_ESPERA, "Cupo de selección completo"),
    ("pendientes", "Pendientes", COLOR_PENDIENTE, "A la espera de la selección"),
    ("vacantes", "Cupos libres", AZUL_MEDIO, "Lugares sin cubrir"),
)


class PaginaInicio(ttk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre)
        self.app = app
        self.etiquetas = {}
        self._tarea = None

        centro = ttk.Frame(self, padding=(24, 16))
        centro.pack(fill="both", expand=True)

        # ---------- título ----------
        fila = ttk.Frame(centro)
        fila.pack(fill="x")
        textos = ttk.Frame(fila)
        textos.pack(side="left")
        tk.Label(textos, text="Panel de control", bg=self._fondo(), fg=AZUL_OSCURO,
                 font=(FAMILIA, 20, "bold")).pack(anchor="w")
        tk.Label(textos, text=f"{NOMBRE_APP} · {SUBTITULO_APP}", bg=self._fondo(),
                 fg=GRIS_TEXTO, font=(FAMILIA, 10)).pack(anchor="w")
        crear_boton(fila, "Actualizar", self.refrescar, icono="actualizar").pack(
            side="right", pady=6)

        # ---------- accesos a las secciones ----------
        accesos = ttk.Frame(centro)
        accesos.pack(fill="x", pady=(14, 12))
        for i, (clave, titulo, icono) in enumerate(ACCESOS):
            imagen = cargar_icono(icono, "azul", 32)
            boton = tk.Button(
                accesos, text=titulo, image=imagen, compound="top", bg=BLANCO,
                fg=AZUL_OSCURO, activebackground="#E6EEF8", activeforeground=AZUL_OSCURO,
                relief="flat", bd=0, cursor="hand2", font=(FAMILIA, 10, "bold"),
                pady=10, highlightthickness=1, highlightbackground=GRIS_BORDE,
                command=lambda c=clave: app.mostrar(c),
            )
            boton.image = imagen
            boton.grid(row=0, column=i, padx=4, sticky="nsew")
            accesos.columnconfigure(i, weight=1, uniform="acceso")

        # ---------- tarjetas estadísticas ----------
        tarjetas = ttk.Frame(centro)
        tarjetas.pack(fill="x")
        for i, (clave, titulo, color, nota) in enumerate(TARJETAS):
            marco, etiqueta = crear_tarjeta(tarjetas, titulo, "0", color, nota)
            marco.grid(row=i // 4, column=i % 4, padx=4, pady=4, sticky="nsew")
            tarjetas.columnconfigure(i % 4, weight=1, uniform="tarjeta")
            self.etiquetas[clave] = etiqueta

        # ---------- estado por comisión ----------
        ttk.Label(centro, text="Estado por comisión",
                  font=(FAMILIA, 12, "bold")).pack(anchor="w", pady=(12, 4))
        marco, self.tabla = crear_tabla(centro, (
            ("id", "ID", 40), ("curso", "Curso", 170), ("codigo", "Comisión", 90),
            ("criterio", "Criterio", 80), ("total", "Cupo total", 85),
            ("cupo_sel", "Cupo selección", 105), ("inscriptos", "Inscriptos", 85),
            ("sel", "Seleccionados", 105), ("espera", "En espera", 85),
            ("pend", "Pendientes", 90), ("libres", "Cupos libres", 95),
        ), altura=5)
        marco.pack(fill="both", expand=True)

    @staticmethod
    def _fondo():
        from config import color_fondo
        return color_fondo

    # ---------- datos ----------
    def refrescar(self):
        """Vuelve a leer SQLite y actualiza tarjetas y tabla."""
        try:
            datos = obtener_estadisticas()
            resumen = obtener_resumen_comisiones()
        except Exception as error:          # la pantalla no debe romperse nunca
            print(f"Error al actualizar el panel de control: {error}")
            return
        for clave, etiqueta in self.etiquetas.items():
            etiqueta.config(text=str(datos[clave]))
        llenar_tabla(self.tabla, resumen)

    def al_mostrar(self):
        self.refrescar()
        self._programar()

    def _programar(self):
        """Actualiza solo mientras Inicio está a la vista (cambios de otros usuarios)."""
        if self._tarea is not None:
            self.after_cancel(self._tarea)
        self._tarea = self.after(INTERVALO_ACTUALIZACION, self._actualizar_periodico)

    def _actualizar_periodico(self):
        self._tarea = None
        if self.app.actual == "inicio":
            self.refrescar()
            self._programar()
