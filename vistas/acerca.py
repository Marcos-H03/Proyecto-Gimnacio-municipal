"""Vista institucional del proyecto."""
import tkinter as tk
from tkinter import ttk

from config import NOMBRE_APP, VERSION
from vistas.componentes import PaginaBase, cargar_icono


class PaginaAcerca(PaginaBase):
    titulo = "Acerca de"
    icono = "acerca"

    def construir(self, cuerpo):
        encabezado = ttk.Frame(cuerpo)
        encabezado.pack(anchor="w", pady=(6, 0))
        edificio = cargar_icono("edificio", "azul", 64)
        if edificio is not None:
            tk.Label(encabezado, image=edificio, bg=self._fondo()).pack(side="left", padx=(0, 14))
        textos = ttk.Frame(encabezado)
        textos.pack(side="left")
        ttk.Label(textos, text=NOMBRE_APP, font=("", 20, "bold")).pack(anchor="w")
        ttk.Label(textos, text="Sistema de gestión e inscripción a cursos municipales",
                  font=("", 12)).pack(anchor="w", pady=2)
        ttk.Label(textos, text=f"Versión {VERSION}", style="Secundario.TLabel").pack(anchor="w")
        ttk.Separator(cuerpo).pack(fill="x", pady=16)
        ttk.Label(cuerpo, text="Proyecto de programación 2026",
                  font=("", 14, "bold")).pack(anchor="w")
        ttk.Label(
            cuerpo,
            text=("Creditos:\n"
                  "Curso: [Programación]\n"
                  "Docente: [Jesmar Rojas]\n"
                  "Integrantes: [Marcos Herrera.]"),
            justify="left", font=("", 11)
        ).pack(anchor="w", pady=8)
        ttk.Label(cuerpo, text="Desarrollado con Python, Tkinter y SQLite. "
                  "Exportación con ReportLab, python-docx y openpyxl.",
                  style="Secundario.TLabel").pack(anchor="w", pady=8)

    @staticmethod
    def _fondo():
        from config import color_fondo
        return color_fondo
