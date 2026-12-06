"""Vista de comisiones.py."""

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
    COLOR_NEUTRO_HOVER, COLOR_OK, COLOR_ERROR,
)
CRITERIOS = ("SORTEO", "ORDEN")

class PaginaComisiones(PaginaBase):
    titulo = "Gestión de comisiones"
    icono = "comisiones"

    def construir(self, cuerpo):
        self.comisiones = {}        # {id_comision: fila de listar_comisiones()}
        self.id_por_texto = {}      # {"1 - Natación": 1}  (lo que muestra el combo)
        self.texto_por_id = {}

        formulario = ttk.LabelFrame(cuerpo, text="Datos de la comisión", padding=10)
        formulario.pack(fill="x")

        ttk.Label(formulario, text="Curso:").grid(row=0, column=0, sticky="w")
        self.var_curso = tk.StringVar()
        self.combo_curso = ttk.Combobox(formulario, textvariable=self.var_curso,
                                        state="readonly", width=28, font=default_font)
        self.combo_curso.grid(row=0, column=1, padx=8, pady=4, sticky="w")

        ttk.Label(formulario, text="Código de la comisión:").grid(
            row=0, column=2, sticky="w", padx=(20, 0))
        self.var_codigo = tk.StringVar()
        entrada = ttk.Entry(formulario, textvariable=self.var_codigo, width=18,
                            font=default_font)
        entrada.grid(row=0, column=3, padx=8, pady=4, sticky="w")
        entrada.bind("<Return>", lambda _e: self.agregar())

        ttk.Label(formulario, text="Cupo total:").grid(row=1, column=0, sticky="w")
        self.var_total = tk.StringVar(value="1")
        ttk.Spinbox(formulario, from_=1, to=999, textvariable=self.var_total,
                    width=8, font=default_font).grid(row=1, column=1, padx=8, pady=4, sticky="w")

        ttk.Label(formulario, text="Cupo de selección:").grid(
            row=1, column=2, sticky="w", padx=(20, 0))
        self.var_seleccion = tk.StringVar(value="1")
        ttk.Spinbox(formulario, from_=1, to=999, textvariable=self.var_seleccion,
                    width=8, font=default_font).grid(row=1, column=3, padx=8, pady=4, sticky="w")

        botones = ttk.Frame(formulario)
        botones.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        crear_boton(botones, "Agregar comisión", self.agregar).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Editar seleccionada", self.editar).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Eliminar seleccionada", self.eliminar, color=COLOR_PELIGRO,
                    color_hover=COLOR_PELIGRO_HOVER).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Limpiar", self.limpiar, color=COLOR_NEUTRO,
                    color_hover=COLOR_NEUTRO_HOVER).pack(side="left")

        marco, self.tabla = crear_tabla(cuerpo, (
            ("id", "ID", 60), ("codigo", "Código", 130), ("curso", "Curso", 250),
            ("total", "Cupo total", 100), ("seleccion", "Cupo selección", 120),
            ("inscriptos", "Inscriptos", 100)))
        marco.pack(fill="both", expand=True, pady=(12, 0))
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def al_mostrar(self):
        self._cargar_cursos()
        self.refrescar()

    # ---------- datos ----------
    def _cargar_cursos(self):
        """Llena el desplegable de cursos (puede haber cambiado en la otra pantalla)."""
        actual = self.id_por_texto.get(self.var_curso.get())
        cursos = listar_cursos()
        self.id_por_texto = {f"{c[0]} - {c[1]}": c[0] for c in cursos}
        self.texto_por_id = {v: k for k, v in self.id_por_texto.items()}
        self.combo_curso["values"] = list(self.id_por_texto)
        self.var_curso.set(self.texto_por_id.get(actual, ""))

    def refrescar(self):
        filas = listar_comisiones()
        self.comisiones = {f[0]: f for f in filas}
        llenar_tabla(self.tabla, [(f[0], f[1], f[5], f[2], f[3], contar_inscriptos(f[0]))
                                  for f in filas])

    def limpiar(self):
        self.var_codigo.set("")
        self.var_total.set("1")
        self.var_seleccion.set("1")
        self.tabla.selection_remove(self.tabla.selection())

    def _al_seleccionar(self, _evento=None):
        c = self.comisiones.get(id_seleccionado(self.tabla))
        if c:
            self.var_curso.set(self.texto_por_id.get(c[4], ""))
            self.var_codigo.set(c[1])
            self.var_total.set(str(c[2]))
            self.var_seleccion.set(str(c[3]))

    def _leer_formulario(self, id_actual=None):
        """Valida el formulario. Devuelve (codigo, total, seleccion, id_curso) o None."""
        id_curso = self.id_por_texto.get(self.var_curso.get())
        codigo = self.var_codigo.get().strip()
        try:
            total = int(self.var_total.get())
            seleccion = int(self.var_seleccion.get())
        except (TypeError, ValueError):
            total = seleccion = None
        if id_curso is None:
            aviso("Dato faltante", "Elija el curso al que pertenece la comisión.\n"
                  "(Si no hay cursos, créelos primero en «Gestión cursos».)")
        elif not codigo:
            aviso("Dato faltante", "El código de la comisión no puede estar vacío.")
        elif total is None or seleccion is None or total <= 0 or seleccion <= 0:
            aviso("Dato incorrecto", "Los cupos deben ser números enteros mayores que cero.")
        elif seleccion > total:
            aviso("Dato incorrecto", "El cupo de selección no puede superar el cupo total.")
        elif any(c[0] != id_actual and c[4] == id_curso and c[1].lower() == codigo.lower()
                 for c in self.comisiones.values()):
            aviso("Comisión repetida", f"Ese curso ya tiene una comisión con el código «{codigo}».")
        else:
            return codigo, total, seleccion, id_curso
        return None

    # ---------- acciones ----------
    def agregar(self):
        datos = self._leer_formulario()
        if datos is None:
            return
        codigo, total, seleccion, id_curso = datos
        if agregar_comision(codigo, total, seleccion, id_curso):
            self.limpiar()
            self.refrescar()
            self.mensaje(f"Comisión «{codigo}» agregada correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo agregar la comisión.")

    def editar(self):
        id_comision = id_seleccionado(self.tabla)
        if id_comision is None:
            messagebox.showinfo("Elija una comisión",
                                "Seleccione una comisión de la tabla para editarla.")
            return
        datos = self._leer_formulario(id_comision)
        if datos is None:
            return
        codigo, total, seleccion, id_curso = datos
        inscriptos = contar_inscriptos(id_comision)
        if total < inscriptos:
            aviso("Cupo insuficiente",
                  f"El cupo total no puede ser menor a las inscripciones actuales ({inscriptos}).")
            return
        if actualizar_comision(id_comision, codigo, total, seleccion, id_curso):
            self.limpiar()
            self.refrescar()
            self.mensaje("Comisión actualizada correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo actualizar la comisión.")

    def eliminar(self):
        id_comision = id_seleccionado(self.tabla)
        if id_comision is None:
            messagebox.showinfo("Elija una comisión",
                                "Seleccione una comisión de la tabla para eliminarla.")
            return
        codigo = self.comisiones[id_comision][1]
        if not messagebox.askyesno(
                "Confirmar eliminación",
                f"Se eliminará la comisión «{codigo}» junto con sus "
                f"{contar_inscriptos(id_comision)} inscripción(es), y las personas que "
                "queden sin inscripción.\n\n¿Desea continuar?", icon="warning"):
            return
        if eliminar_comision(id_comision):
            self.limpiar()
            self.refrescar()
            self.mensaje(f"Comisión «{codigo}» eliminada.")
        else:
            messagebox.showerror("Error", "No se pudo eliminar la comisión.")


# ======================================================================
# GESTIÓN DE INSCRIPCIONES
# ======================================================================
