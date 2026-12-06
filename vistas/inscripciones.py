"""Vista de inscripciones.py."""

import tkinter as tk
from tkinter import ttk, messagebox

from operaciones import *
from operaciones import _validar_datos_persona
from config import (
    color_fondo, color_boton, color_boton_hover, color_boton_activo,
    color_boton_texto, color_panel_fondo, color_panel_borde,
    default_font, result_font, fuente_titulo,
)
from basededatos import normalizar
from vistas.componentes import (
    PaginaBase, crear_boton, crear_tabla, llenar_tabla, id_seleccionado,
    aviso, COLOR_PELIGRO, COLOR_PELIGRO_HOVER, COLOR_NEUTRO,
    COLOR_NEUTRO_HOVER, COLOR_OK, COLOR_ERROR,
)
CRITERIOS = ("SORTEO", "ORDEN")

class PaginaInscripciones(PaginaBase):
    titulo = "Gestión de inscripciones"
    icono = "inscripciones"

    # (clave, etiqueta) de los datos de la persona, de a dos por renglón.
    CAMPOS = (
        ("dni", "DNI:"), ("nombre", "Nombre:"),
        ("apellido", "Apellido:"), ("fecha_nac", "Fecha nac. (AAAA-MM-DD):"),
        ("direccion", "Dirección:"), ("localidad", "Localidad:"),
        ("telefono", "Teléfono (opcional):"), ("email", "Email (opcional):"),
    )

    def construir(self, cuerpo):
        self.comisiones = {}
        self.id_por_texto = {}
        self.texto_por_id = {}
        self._filas = []

        formulario = ttk.LabelFrame(cuerpo, text="Nueva inscripción", padding=10)
        formulario.pack(fill="x")

        ttk.Label(formulario, text="Comisión:").grid(row=0, column=0, sticky="w")
        self.var_comision = tk.StringVar()
        self.combo_comision = ttk.Combobox(formulario, textvariable=self.var_comision,
                                           state="readonly", width=60, font=default_font)
        self.combo_comision.grid(row=0, column=1, columnspan=3, padx=8, pady=4, sticky="w")

        self.vars = {}
        for posicion, (clave, etiqueta) in enumerate(self.CAMPOS):
            fila = 1 + posicion // 2
            columna = (posicion % 2) * 2
            ttk.Label(formulario, text=etiqueta).grid(
                row=fila, column=columna, sticky="w", padx=(20 if columna else 0, 0))
            self.vars[clave] = tk.StringVar()
            ttk.Entry(formulario, textvariable=self.vars[clave], width=28,
                      font=default_font).grid(row=fila, column=columna + 1,
                                              padx=8, pady=3, sticky="w")

        botones = ttk.Frame(formulario)
        botones.grid(row=5, column=0, columnspan=4, sticky="w", pady=(8, 0))
        crear_boton(botones, "Registrar inscripción", self.registrar, icono="agregar").pack(side="left", padx=(0, 8))
        crear_boton(botones, "Cambiar de comisión", self.cambiar_comision).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Eliminar seleccionada", self.eliminar, color=COLOR_PELIGRO,
                    color_hover=COLOR_PELIGRO_HOVER).pack(side="left", padx=(0, 8))
        crear_boton(botones, "Limpiar", self.limpiar, color=COLOR_NEUTRO,
                    color_hover=COLOR_NEUTRO_HOVER).pack(side="left")

        ttk.Label(cuerpo, text="Para cambiar de comisión: elija una inscripción en la tabla "
                  "y la nueva comisión en el desplegable.").pack(anchor="w", pady=(8, 0))

        # Buscador compacto: filtra la tabla mientras se escribe.
        busqueda = ttk.Frame(cuerpo)
        busqueda.pack(fill="x", pady=(8, 0))
        ttk.Label(busqueda, text="Buscar:").pack(side="left")
        self.var_busqueda = tk.StringVar()
        self.entrada_busqueda = ttk.Entry(busqueda, textvariable=self.var_busqueda,
                                          width=22, font=default_font)
        self.entrada_busqueda.pack(side="left", padx=8)
        self.var_busqueda.trace_add("write", lambda *_a: self._aplicar_busqueda())
        crear_boton(busqueda, "Limpiar búsqueda", lambda: self.var_busqueda.set(""),
                    color=COLOR_NEUTRO, color_hover=COLOR_NEUTRO_HOVER,
                    padx=8, pady=2).pack(side="left")
        self.lbl_cuenta = ttk.Label(busqueda, text="", style="Secundario.TLabel")
        self.lbl_cuenta.pack(side="left", padx=12)

        marco, self.tabla = crear_tabla(cuerpo, (
            ("id", "ID", 50), ("fecha", "Fecha", 140), ("estado", "Estado", 105),
            ("dni", "DNI", 90), ("persona", "Persona", 190),
            ("comision", "Comisión", 90), ("curso", "Curso", 180)), altura=7)
        marco.pack(fill="both", expand=True, pady=(6, 0))
        self.tabla.tag_configure("seleccionado", foreground=COLOR_OK)

    def al_mostrar(self):
        self._cargar_comisiones()
        self.refrescar()

    # ---------- datos ----------
    def _cargar_comisiones(self):
        actual = self.id_por_texto.get(self.var_comision.get())
        filas = listar_comisiones()
        self.comisiones = {c[0]: c for c in filas}
        self.id_por_texto = {etiqueta_comision(c): c[0] for c in filas}
        self.texto_por_id = {v: k for k, v in self.id_por_texto.items()}
        self.combo_comision["values"] = list(self.id_por_texto)
        self.var_comision.set(self.texto_por_id.get(actual, ""))

    def refrescar(self):
        # listar_inscripciones_detalle: (id, fecha, estado, dni, nombre, apellido,
        # codigo, curso). El estado es Seleccionado, En espera o Pendiente.
        self._filas = [(i[0], i[1], i[2], i[3], f"{i[4]} {i[5]}", i[6], i[7])
                       for i in listar_inscripciones_detalle()]
        self._aplicar_busqueda()

    def _aplicar_busqueda(self):
        """Muestra solo las inscripciones que contienen todas las palabras escritas
        (DNI, nombre, apellido, comisión, curso o estado; sin importar acentos)."""
        palabras = normalizar(self.var_busqueda.get()).split()
        filas = [f for f in self._filas
                 if all(p in normalizar(" ".join(str(x) for x in f[2:])) for p in palabras)]
        llenar_tabla(self.tabla, filas, etiqueta=lambda f: f[2])
        if palabras:
            self.lbl_cuenta.config(text=f"{len(filas)} de {len(self._filas)} inscripciones")
        else:
            self.lbl_cuenta.config(text=f"{len(self._filas)} inscripciones")

    def limpiar(self):
        for variable in self.vars.values():
            variable.set("")
        self.tabla.selection_remove(self.tabla.selection())

    # ---------- acciones ----------
    def registrar(self):
        id_comision = self.id_por_texto.get(self.var_comision.get())
        if id_comision is None:
            aviso("Dato faltante", "Elija la comisión en la que se inscribe la persona.")
            return
        d = {clave: variable.get().strip() for clave, variable in self.vars.items()}

        # Reutilizamos la validación de operaciones.py para dar el mensaje exacto.
        error = _validar_datos_persona(d["nombre"], d["apellido"], d["dni"],
                                       d["email"], d["telefono"], d["fecha_nac"])
        if error:
            aviso("Datos incorrectos", error)
            return
        existente = buscar_persona_por_dni(d["dni"])
        if existente is not None:
            aviso("Persona ya inscripta",
                  f"{existente[2]} {existente[3]} ya está inscripta.\n"
                  "Use «Cambiar de comisión» si quiere moverla a otra.")
            return
        if contar_inscriptos(id_comision) >= self.comisiones[id_comision][2]:
            aviso("Comisión completa", "La comisión elegida ya alcanzó su cupo total.")
            return

        if registrar_inscripcion_con_persona(
                id_comision, d["nombre"], d["apellido"], d["dni"], d["email"],
                d["telefono"], d["fecha_nac"], d["direccion"], d["localidad"]):
            self.limpiar()
            self._cargar_comisiones()      # se actualiza el "inscriptos/cupo" del combo
            self.refrescar()
            self.mensaje(f"Inscripción de {d['nombre']} {d['apellido']} registrada correctamente.")
        else:
            messagebox.showerror("Error", "No se pudo registrar la inscripción.")

    def cambiar_comision(self):
        id_inscripcion = id_seleccionado(self.tabla)
        if id_inscripcion is None:
            messagebox.showinfo("Elija una inscripción",
                                "Seleccione una inscripción de la tabla.")
            return
        id_comision = self.id_por_texto.get(self.var_comision.get())
        if id_comision is None:
            messagebox.showinfo("Elija la nueva comisión",
                                "Elija en el desplegable la comisión a la que quiere pasarla.")
            return
        if contar_inscriptos(id_comision) >= self.comisiones[id_comision][2]:
            aviso("Comisión completa", "La comisión elegida ya alcanzó su cupo total.")
            return
        if actualizar_inscripcion(id_inscripcion, id_comision):
            self._cargar_comisiones()
            self.refrescar()
            self.mensaje("Inscripción cambiada de comisión. Queda como pendiente en la nueva.")
        else:
            aviso("No se pudo cambiar",
                  "Verifique que la comisión elegida sea distinta de la actual.")

    def eliminar(self):
        id_inscripcion = id_seleccionado(self.tabla)
        if id_inscripcion is None:
            messagebox.showinfo("Elija una inscripción",
                                "Seleccione una inscripción de la tabla para eliminarla.")
            return
        persona = self.tabla.item(str(id_inscripcion), "values")[4]
        if not messagebox.askyesno(
                "Confirmar eliminación",
                f"Se eliminará la inscripción de {persona}.\n"
                "La persona también se elimina, porque no puede existir una persona "
                "sin inscripción.\n\n¿Desea continuar?", icon="warning"):
            return
        if eliminar_inscripcion(id_inscripcion):
            self._cargar_comisiones()
            self.refrescar()
            self.mensaje(f"Inscripción de {persona} eliminada.")
        else:
            messagebox.showerror("Error", "No se pudo eliminar la inscripción.")


# ======================================================================
# REALIZAR SELECCIÓN
# ======================================================================
