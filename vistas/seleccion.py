"""Vista de seleccion.py."""

import tkinter as tk
from tkinter import ttk, messagebox

from operaciones import *
from operaciones import _validar_datos_persona
from config import (
    color_fondo, color_boton, color_boton_hover, color_boton_activo,
    color_boton_texto, color_panel_fondo, color_panel_borde,
    default_font, result_font, fuente_titulo,
)
from vistas.componentes import (
    PaginaBase, crear_boton, crear_tabla, llenar_tabla, id_seleccionado,
    aviso, COLOR_PELIGRO, COLOR_PELIGRO_HOVER, COLOR_NEUTRO,
    COLOR_NEUTRO_HOVER, COLOR_OK, COLOR_ERROR, FUENTE_SUBTITULO,
)
CRITERIOS = ("SORTEO", "ORDEN")

class PaginaSeleccion(PaginaBase):
    titulo = "Realizar selección"
    icono = "seleccion"

    def construir(self, cuerpo):
        self.comisiones = {}
        self.id_por_texto = {}
        self.texto_por_id = {}

        panel = ttk.LabelFrame(cuerpo, text="Selección de personas", padding=10)
        panel.pack(fill="x")

        ttk.Label(panel, text="Comisión:").grid(row=0, column=0, sticky="w")
        self.var_comision = tk.StringVar()
        self.combo_comision = ttk.Combobox(panel, textvariable=self.var_comision,
                                           state="readonly", width=60, font=default_font)
        self.combo_comision.grid(row=0, column=1, padx=8, pady=4, sticky="w")
        self.combo_comision.bind("<<ComboboxSelected>>", self._al_elegir_combo)

        botones = ttk.Frame(panel)
        botones.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))
        crear_boton(botones, "Seleccionar la comisión elegida",
                    self.seleccionar_una).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Seleccionar todas las comisiones",
                    self.seleccionar_todas).pack(side="left")

        marco, self.tabla = crear_tabla(cuerpo, (
            ("id", "ID", 50), ("curso", "Curso", 190), ("codigo", "Comisión", 100),
            ("criterio", "Criterio", 90), ("inscriptos", "Inscriptos", 90),
            ("seleccionados", "Seleccionados", 110), ("espera", "En espera", 95),
            ("pendientes", "Pendientes", 95),
            ("cupo", "Cupo selección", 120)), altura=6)
        marco.pack(fill="both", expand=True, pady=(12, 0))
        self.tabla.bind("<<TreeviewSelect>>", self._al_elegir_tabla)

        ttk.Label(cuerpo, text="Pendientes y lista de espera de la comisión elegida:",
                  font=FUENTE_SUBTITULO).pack(anchor="w", pady=(10, 0))
        marco2, self.tabla_espera = crear_tabla(cuerpo, (
            ("id", "ID inscripción", 120), ("dni", "DNI", 120),
            ("nombre", "Nombre", 200), ("apellido", "Apellido", 200),
            ("estado", "Estado", 110)), altura=5)
        marco2.pack(fill="both", expand=True, pady=(4, 0))

    def al_mostrar(self):
        self.refrescar()

    # ---------- datos ----------
    def refrescar(self):
        actual = self.id_por_texto.get(self.var_comision.get())
        filas = listar_comisiones()
        self.comisiones = {c[0]: c for c in filas}
        self.id_por_texto = {etiqueta_comision(c): c[0] for c in filas}
        self.texto_por_id = {v: k for k, v in self.id_por_texto.items()}
        self.combo_comision["values"] = list(self.id_por_texto)
        self.var_comision.set(self.texto_por_id.get(actual, ""))

        # obtener_resumen_comisiones: (id, curso, codigo, criterio, cupo_total,
        # cupo_seleccion, inscriptos, seleccionados, en_espera, pendientes, vacantes)
        resumen = [(r[0], r[1], r[2], r[3], r[6], r[7], r[8], r[9], r[5])
                   for r in sorted(obtener_resumen_comisiones(), key=lambda r: r[0])]
        llenar_tabla(self.tabla, resumen)
        if actual in self.comisiones:
            self.tabla.selection_set(str(actual))
        self._mostrar_espera(actual)

    def _mostrar_espera(self, id_comision):
        # Todas las inscripciones de la comisión que no fueron seleccionadas.
        filas = []
        if id_comision:
            filas = [(f[0], f[3], f[4], f[5], f[2])
                     for f in listar_inscripciones_detalle({"id_comision": id_comision})
                     if f[2] != ESTADO_SELECCIONADO]
        llenar_tabla(self.tabla_espera, filas, etiqueta=lambda f: f[4])

    def _al_elegir_tabla(self, _evento=None):
        id_comision = id_seleccionado(self.tabla)
        if id_comision is not None:
            self.var_comision.set(self.texto_por_id.get(id_comision, ""))
            self._mostrar_espera(id_comision)

    def _al_elegir_combo(self, _evento=None):
        id_comision = self.id_por_texto.get(self.var_comision.get())
        if id_comision is not None:
            self.tabla.selection_set(str(id_comision))   # dispara _al_elegir_tabla

    # ---------- acciones ----------
    def seleccionar_una(self):
        id_comision = self.id_por_texto.get(self.var_comision.get())
        if id_comision is None:
            messagebox.showinfo("Elija una comisión", "Elija la comisión en la que quiere hacer la selección.")
            return
        c = self.comisiones[id_comision]
        if not messagebox.askyesno(
                "Confirmar selección",
                f"Se hará la selección en «{c[5]} / {c[1]}».\n"
                "Las personas seleccionadas no se pueden deseleccionar.\n\n¿Desea continuar?"):
            return
        cantidad = seleccionar_comision(id_comision)
        self.refrescar()
        if cantidad > 0:
            self.mensaje(f"Se seleccionaron {cantidad} persona(s) en {c[5]} / {c[1]}.")
        else:
            self.mensaje("No se seleccionó a nadie: el cupo de selección ya está completo "
                         "o no hay inscriptos pendientes.", error=True)

    def seleccionar_todas(self):
        if not self.comisiones:
            messagebox.showinfo("Sin comisiones", "Todavía no hay comisiones cargadas.")
            return
        if not messagebox.askyesno(
                "Confirmar selección",
                "Se hará la selección en TODAS las comisiones.\n"
                "Las personas seleccionadas no se pueden deseleccionar.\n\n¿Desea continuar?"):
            return
        cantidad = seleccionar_todas_las_comisiones()
        self.refrescar()
        self.mensaje(f"Selección finalizada. Se seleccionaron {cantidad} persona(s).",
                     error=(cantidad == 0))


# ======================================================================
# VENTANA PRINCIPAL
# ======================================================================
