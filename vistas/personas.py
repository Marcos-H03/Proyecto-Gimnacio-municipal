"""Vista de personas registradas: búsqueda dinámica, filtros y ordenamiento."""
import tkinter as tk
from tkinter import ttk

from config import GRIS_TEXTO
from operaciones import (
    ESTADOS, ORDENES_PERSONAS, ORDEN_PERSONAS_POR_DEFECTO, buscar_personas,
    listar_comisiones, listar_cursos, listar_localidades,
)
from vistas.componentes import (
    FUENTE_SUBTITULO, PaginaBase, crear_boton, crear_tabla, llenar_tabla,
    default_font,
)

TODOS_CURSOS = "Todos los cursos"
TODAS_COMISIONES = "Todas las comisiones"
TODAS_LOCALIDADES = "Todas las localidades"
TODOS_ESTADOS = "Todos los estados"

# Retardo (ms) antes de buscar mientras la persona sigue escribiendo.
RETARDO_BUSQUEDA = 150

# Columnas que se pueden ordenar haciendo clic en el encabezado:
# clave de columna -> (orden ascendente, orden descendente).
ORDEN_POR_ENCABEZADO = {
    "apellido": ("Apellido (A-Z)", "Apellido (Z-A)"),
    "nombre": ("Nombre (A-Z)", "Nombre (Z-A)"),
    "dni": ("DNI (menor a mayor)", "DNI (mayor a menor)"),
}


class PaginaPersonas(PaginaBase):
    titulo = "Personas registradas"
    icono = "personas"

    def construir(self, cuerpo):
        self._tarea = None
        self.bind("<Destroy>", self._cancelar_pendiente)
        self.id_curso_por_texto = {}
        self.id_comision_por_texto = {}
        self.total_personas = 0

        # ---------- buscador y filtros ----------
        panel = ttk.LabelFrame(cuerpo, text="Buscar y filtrar", padding=10)
        panel.pack(fill="x")

        ttk.Label(panel, text="Buscar:").grid(row=0, column=0, sticky="w")
        self.var_texto = tk.StringVar()
        self.entrada = ttk.Entry(panel, textvariable=self.var_texto, width=30,
                                 font=default_font)
        self.entrada.grid(row=0, column=1, columnspan=2, padx=8, pady=4, sticky="w")
        ttk.Label(panel, text="Nombre, apellido o DNI (parcial)",
                  style="Secundario.TLabel").grid(row=0, column=3, columnspan=2,
                                                  sticky="w")
        self.var_texto.trace_add("write", lambda *_a: self._programar_busqueda())

        ttk.Label(panel, text="Ordenar por:").grid(row=0, column=5, sticky="e",
                                                    padx=(14, 0))
        self.var_orden = tk.StringVar(value=ORDEN_PERSONAS_POR_DEFECTO)
        combo_orden = ttk.Combobox(panel, textvariable=self.var_orden, state="readonly",
                                   values=list(ORDENES_PERSONAS), width=22,
                                   font=default_font)
        combo_orden.grid(row=0, column=6, padx=8, pady=4, sticky="w")
        combo_orden.bind("<<ComboboxSelected>>", lambda _e: self.buscar())

        self.var_curso = tk.StringVar(value=TODOS_CURSOS)
        self.combo_curso = self._combo(panel, 1, 0, "Curso:", self.var_curso, 17)
        self.combo_curso.bind("<<ComboboxSelected>>", self._al_cambiar_curso)

        self.var_comision = tk.StringVar(value=TODAS_COMISIONES)
        self.combo_comision = self._combo(panel, 1, 2, "Comisión:", self.var_comision, 20)
        self.combo_comision.bind("<<ComboboxSelected>>", lambda _e: self.buscar())

        self.var_localidad = tk.StringVar(value=TODAS_LOCALIDADES)
        self.combo_localidad = self._combo(panel, 1, 4, "Localidad:", self.var_localidad, 15)
        self.combo_localidad.bind("<<ComboboxSelected>>", lambda _e: self.buscar())

        self.var_estado = tk.StringVar(value=TODOS_ESTADOS)
        self.combo_estado = self._combo(panel, 1, 6, "Estado:", self.var_estado, 14)
        self.combo_estado["values"] = [TODOS_ESTADOS, *ESTADOS]
        self.combo_estado.bind("<<ComboboxSelected>>", lambda _e: self.buscar())

        botones = ttk.Frame(panel)
        botones.grid(row=2, column=0, columnspan=8, sticky="w", pady=(8, 0))
        crear_boton(botones, "Limpiar filtros", self.limpiar, icono="limpiar",
                    color="#6B7A8F", color_hover="#55647A").pack(side="left", padx=(0, 8))
        crear_boton(botones, "Exportar estos resultados", self.exportar,
                    icono="exportar").pack(side="left")

        # ---------- resultados ----------
        self.lbl_cuenta = ttk.Label(cuerpo, text="", font=FUENTE_SUBTITULO)
        self.lbl_cuenta.pack(anchor="w", pady=(12, 4))
        marco, self.tabla = crear_tabla(cuerpo, (
            ("id", "ID", 45), ("dni", "DNI", 85), ("nombre", "Nombre", 105),
            ("apellido", "Apellido", 110), ("telefono", "Teléfono", 95),
            ("email", "Email", 150), ("localidad", "Localidad", 85),
            ("curso", "Curso", 120), ("comision", "Comisión", 80),
            ("estado", "Estado", 95),
        ), altura=14)
        marco.pack(fill="both", expand=True)
        for clave in ORDEN_POR_ENCABEZADO:
            self.tabla.heading(clave, command=lambda c=clave: self._ordenar_por(c))

    # ---------- construcción auxiliar ----------
    def _combo(self, padre, fila, columna, etiqueta, variable, ancho):
        ttk.Label(padre, text=etiqueta).grid(row=fila, column=columna, sticky="w",
                                              padx=(14 if columna else 0, 0))
        combo = ttk.Combobox(padre, textvariable=variable, state="readonly",
                             width=ancho, font=default_font)
        combo.grid(row=fila, column=columna + 1, padx=8, pady=4, sticky="w")
        return combo

    # ---------- datos de los desplegables ----------
    def _cargar_opciones(self):
        """Actualiza los desplegables (cursos, comisiones y localidades pueden cambiar)."""
        cursos = listar_cursos()
        self.id_curso_por_texto = {c[1]: c[0] for c in cursos}
        self.combo_curso["values"] = [TODOS_CURSOS, *self.id_curso_por_texto]
        if self.var_curso.get() not in self.combo_curso["values"]:
            self.var_curso.set(TODOS_CURSOS)

        localidades = listar_localidades()
        self.combo_localidad["values"] = [TODAS_LOCALIDADES, *localidades]
        if self.var_localidad.get() not in self.combo_localidad["values"]:
            self.var_localidad.set(TODAS_LOCALIDADES)

        self._cargar_comisiones()

    def _cargar_comisiones(self):
        """Las comisiones ofrecidas dependen del curso elegido."""
        id_curso = self.id_curso_por_texto.get(self.var_curso.get())
        self.id_comision_por_texto = {}
        for c in listar_comisiones():           # (id, codigo, total, sel, id_curso, curso)
            if id_curso is None or c[4] == id_curso:
                etiqueta = c[1] if id_curso else f"{c[1]} · {c[5]}"
                self.id_comision_por_texto[etiqueta] = c[0]
        self.combo_comision["values"] = [TODAS_COMISIONES, *self.id_comision_por_texto]
        if self.var_comision.get() not in self.combo_comision["values"]:
            self.var_comision.set(TODAS_COMISIONES)

    # ---------- eventos ----------
    def _al_cambiar_curso(self, _evento=None):
        self._cargar_comisiones()
        self.buscar()

    def _cancelar_pendiente(self, _evento=None):
        if self._tarea is not None:
            try:
                self.after_cancel(self._tarea)
            except tk.TclError:
                pass
            self._tarea = None

    def _programar_busqueda(self):
        """Busca mientras se escribe, esperando una pausa corta para no saturar."""
        if self._tarea is not None:
            self.after_cancel(self._tarea)
        self._tarea = self.after(RETARDO_BUSQUEDA, self.buscar)

    def _ordenar_por(self, clave):
        ascendente, descendente = ORDEN_POR_ENCABEZADO[clave]
        self.var_orden.set(descendente if self.var_orden.get() == ascendente else ascendente)
        self.buscar()

    def filtros_actuales(self):
        """Filtros elegidos en pantalla, en el formato que usa operaciones.py."""
        estado = self.var_estado.get()
        localidad = self.var_localidad.get()
        return {
            "texto": self.var_texto.get().strip(),
            "id_curso": self.id_curso_por_texto.get(self.var_curso.get()),
            "id_comision": self.id_comision_por_texto.get(self.var_comision.get()),
            "localidad": "" if localidad == TODAS_LOCALIDADES else localidad,
            "estado": estado if estado in ESTADOS else "",
        }

    def buscar(self):
        """Ejecuta la búsqueda con los filtros actuales y actualiza la tabla."""
        self._tarea = None
        filtros = self.filtros_actuales()
        self.app.filtros_personas = filtros          # la exportación puede reutilizarlos
        filas = buscar_personas(filtros, self.var_orden.get())
        llenar_tabla(self.tabla, filas, etiqueta=lambda f: f[9])
        activos = any(filtros.values())
        self.lbl_cuenta.config(
            text=f"{len(filas)} persona(s) encontrada(s)"
                 + (f" de {self.total_personas} registradas" if activos else ""))
        if not filas:
            self.mensaje("No se encontraron personas con esos criterios.", error=True)
        else:
            self.mensaje("")

    def limpiar(self):
        self.var_texto.set("")
        self.var_curso.set(TODOS_CURSOS)
        self.var_localidad.set(TODAS_LOCALIDADES)
        self.var_estado.set(TODOS_ESTADOS)
        self.var_orden.set(ORDEN_PERSONAS_POR_DEFECTO)
        self._cargar_comisiones()
        self.var_comision.set(TODAS_COMISIONES)
        self.buscar()
        self.entrada.focus_set()

    def exportar(self):
        """Lleva los resultados filtrados a la pantalla de exportación."""
        self.buscar()
        self.app.preseleccion_exportacion = "personas"
        self.app.mostrar("opciones")

    def al_mostrar(self):
        self._cargar_opciones()
        self.total_personas = len(buscar_personas())
        self.buscar()
        self.entrada.focus_set()
