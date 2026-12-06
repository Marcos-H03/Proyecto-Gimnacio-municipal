"""Vista de cursos.py."""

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

class PaginaCursos(PaginaBase):
    titulo = "Gestión de cursos"
    icono = "cursos"

    def construir(self, cuerpo):
        self.cursos = {}   # {id_curso: (id, nombre, criterio)}

        formulario = ttk.LabelFrame(cuerpo, text="Datos del curso", padding=10)
        formulario.pack(fill="x")

        ttk.Label(formulario, text="Nombre del curso:").grid(row=0, column=0, sticky="w")
        # StringVar: variable "conectada" al Entry; con .get() leemos lo escrito.
        self.var_nombre = tk.StringVar()
        entrada = ttk.Entry(formulario, textvariable=self.var_nombre, width=40,
                            font=default_font)
        entrada.grid(row=0, column=1, padx=8, pady=4, sticky="w")
        entrada.bind("<Return>", lambda _e: self.agregar())   # Enter = Agregar

        ttk.Label(formulario, text="Criterio de selección:").grid(row=1, column=0, sticky="w")
        self.var_criterio = tk.StringVar(value=CRITERIOS[0])
        ttk.Combobox(formulario, textvariable=self.var_criterio, values=CRITERIOS,
                     state="readonly", width=15, font=default_font).grid(
            row=1, column=1, padx=8, pady=4, sticky="w")

        botones = ttk.Frame(formulario)
        botones.grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))
        crear_boton(botones, "Agregar curso", self.agregar).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Editar seleccionado", self.editar).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Eliminar seleccionado", self.eliminar, color=COLOR_PELIGRO,
                    color_hover=COLOR_PELIGRO_HOVER).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Limpiar", self.limpiar, color=COLOR_NEUTRO,
                    color_hover=COLOR_NEUTRO_HOVER).pack(side="left")

        marco, self.tabla = crear_tabla(
            cuerpo, (("id", "ID", 70), ("nombre", "Nombre", 420), ("criterio", "Criterio", 160)))
        marco.pack(fill="both", expand=True, pady=(12, 0))
        # Al elegir una fila, sus datos pasan al formulario para poder editarlos.
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def al_mostrar(self):
        self.refrescar()

    # ---------- acciones ----------
    def refrescar(self):
        filas = listar_cursos()            # cada curso es (id, nombre, criterio)
        self.cursos = {f[0]: f for f in filas}
        llenar_tabla(self.tabla, filas)

    def limpiar(self):
        self.var_nombre.set("")
        self.var_criterio.set(CRITERIOS[0])
        self.tabla.selection_remove(self.tabla.selection())

    def _al_seleccionar(self, _evento=None):
        curso = self.cursos.get(id_seleccionado(self.tabla))
        if curso:
            self.var_nombre.set(curso[1])
            self.var_criterio.set(curso[2])

    def _nombre_valido(self, nombre, id_actual=None):
        if not nombre:
            aviso("Dato faltante", "El nombre del curso no puede estar vacío.")
            return False
        for c in self.cursos.values():
            if c[0] != id_actual and c[1].strip().lower() == nombre.lower():
                aviso("Curso repetido", f"Ya existe un curso llamado «{c[1]}».")
                return False
        return True

    def agregar(self):
        nombre = self.var_nombre.get().strip()
        if not self._nombre_valido(nombre):
            return
        if agregar_curso(nombre, self.var_criterio.get()):
            self.limpiar()
            self.refrescar()
            self.mensaje(f"Curso «{nombre}» agregado correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo agregar el curso.")

    def editar(self):
        id_curso = id_seleccionado(self.tabla)
        if id_curso is None:
            messagebox.showinfo("Elija un curso", "Seleccione un curso de la tabla para editarlo.")
            return
        nombre = self.var_nombre.get().strip()
        if not self._nombre_valido(nombre, id_curso):
            return
        if actualizar_curso(id_curso, nombre, self.var_criterio.get()):
            self.limpiar()
            self.refrescar()
            self.mensaje("Curso actualizado correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo actualizar el curso.")

    def eliminar(self):
        id_curso = id_seleccionado(self.tabla)
        if id_curso is None:
            messagebox.showinfo("Elija un curso", "Seleccione un curso de la tabla para eliminarlo.")
            return
        nombre = self.cursos[id_curso][1]
        cantidad = contar_inscripciones_curso(id_curso)
        if not messagebox.askyesno(
                "Confirmar eliminación",
                f"Se eliminará el curso «{nombre}» junto con todas sus comisiones y "
                f"{cantidad} inscripción(es), y las personas que queden sin inscripción.\n\n"
                "¿Desea continuar?", icon="warning"):
            return
        if eliminar_curso(id_curso):
            self.limpiar()
            self.refrescar()
            self.mensaje(f"Curso «{nombre}» eliminado.")
        else:
            messagebox.showerror("Error", "No se pudo eliminar el curso.")


# ======================================================================
# GESTIÓN DE COMISIONES
# ======================================================================
