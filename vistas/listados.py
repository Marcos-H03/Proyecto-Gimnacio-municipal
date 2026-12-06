"""Vista de listados generales y estados de inscripción."""
import tkinter as tk
from tkinter import ttk

from operaciones import ESTADOS, listar_comisiones, listar_inscripciones_detalle
from vistas.componentes import (
    FUENTE_SUBTITULO, PaginaBase, crear_boton, crear_tabla, default_font,
    llenar_tabla,
)

TODAS = "Todas las comisiones"
TODOS = "Todos los estados"


class PaginaListados(PaginaBase):
    titulo = "Listados"
    icono = "listados"

    def construir(self, cuerpo):
        self.id_por_texto = {}

        panel = ttk.LabelFrame(cuerpo, text="Filtrar el listado", padding=10)
        panel.pack(fill="x")
        ttk.Label(panel, text="Comisión:").grid(row=0, column=0, sticky="w")
        self.var_comision = tk.StringVar(value=TODAS)
        self.combo_comision = ttk.Combobox(panel, textvariable=self.var_comision,
                                           state="readonly", width=34, font=default_font)
        self.combo_comision.grid(row=0, column=1, padx=8, pady=4, sticky="w")
        self.combo_comision.bind("<<ComboboxSelected>>", lambda _e: self.refrescar())

        ttk.Label(panel, text="Estado:").grid(row=0, column=2, sticky="w", padx=(14, 0))
        self.var_estado = tk.StringVar(value=TODOS)
        combo_estado = ttk.Combobox(panel, textvariable=self.var_estado, state="readonly",
                                    values=[TODOS, *ESTADOS], width=18, font=default_font)
        combo_estado.grid(row=0, column=3, padx=8, pady=4, sticky="w")
        combo_estado.bind("<<ComboboxSelected>>", lambda _e: self.refrescar())
        crear_boton(panel, "Limpiar", self.limpiar, icono="limpiar",
                    color="#6B7A8F", color_hover="#55647A").grid(row=0, column=4, padx=8)

        self.lbl_cuenta = ttk.Label(cuerpo, text="", font=FUENTE_SUBTITULO)
        self.lbl_cuenta.pack(anchor="w", pady=(12, 4))
        marco, self.tabla = crear_tabla(cuerpo, (
            ("id", "ID", 55), ("fecha", "Fecha", 145), ("estado", "Estado", 105),
            ("dni", "DNI", 90), ("nombre", "Nombre", 130),
            ("apellido", "Apellido", 130), ("comision", "Comisión", 100),
            ("curso", "Curso", 150)
        ), altura=16)
        marco.pack(fill="both", expand=True)
        ttk.Label(
            cuerpo, style="Secundario.TLabel",
            text=("Estados: Seleccionado (tiene lugar), En espera (la selección completó "
                  "el cupo) y Pendiente (todavía no se realizó la selección)."),
        ).pack(anchor="w", pady=8)

    def _cargar_comisiones(self):
        actual = self.var_comision.get()
        self.id_por_texto = {f"{c[1]} · {c[5]}": c[0] for c in listar_comisiones()}
        self.combo_comision["values"] = [TODAS, *self.id_por_texto]
        if actual not in self.combo_comision["values"]:
            self.var_comision.set(TODAS)

    def refrescar(self):
        estado = self.var_estado.get()
        filas = listar_inscripciones_detalle({
            "id_comision": self.id_por_texto.get(self.var_comision.get()),
            "estado": estado if estado in ESTADOS else "",
        })
        llenar_tabla(self.tabla, filas, etiqueta=lambda f: f[2])
        self.lbl_cuenta.config(text=f"{len(filas)} inscripción(es)")

    def limpiar(self):
        self.var_comision.set(TODAS)
        self.var_estado.set(TODOS)
        self.refrescar()

    def al_mostrar(self):
        self._cargar_comisiones()
        self.refrescar()
