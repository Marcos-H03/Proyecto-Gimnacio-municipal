"""Exportación de información: elegir categorías, columnas, filtros y formatos."""
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from exportacion import FORMATOS, ErrorExportacion, describir_filtros, exportar
from operaciones import CATEGORIAS_EXPORTACION, columnas_categoria, titulo_categoria
from vistas.componentes import PaginaBase, crear_boton, FUENTE_PEQUENA

DESCRIPCIONES = {
    "personas": "Datos personales y de contacto",
    "cursos": "Cursos y criterio de selección",
    "comisiones": "Comisiones, cupos y vacantes",
    "inscripciones": "Inscripciones con su estado",
    "seleccionados": "Personas seleccionadas por comisión",
    "espera": "Listas de espera por comisión",
}
# Categorías marcadas al abrir la pantalla.
MARCADAS_POR_DEFECTO = ("cursos", "comisiones", "inscripciones")
# Formatos marcados al abrir la pantalla.
FORMATOS_POR_DEFECTO = ("xlsx",)


class PaginaOpciones(PaginaBase):
    titulo = "Exportar información"
    icono = "exportar"

    def construir(self, cuerpo):
        self.vars_categoria = {}
        self.vars_columna = {}
        self.vars_formato = {}
        self.carpeta_inicial = os.path.expanduser("~")

        cuerpo.columnconfigure(1, weight=1)

        # ---------- 1. categorías ----------
        panel = ttk.LabelFrame(cuerpo, text="1. ¿Qué querés exportar?", padding=10)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))
        for clave in CATEGORIAS_EXPORTACION:
            variable = tk.BooleanVar(value=clave in MARCADAS_POR_DEFECTO)
            self.vars_categoria[clave] = variable
            ttk.Checkbutton(panel, text=titulo_categoria(clave), variable=variable).pack(
                anchor="w", pady=(4, 0))
            ttk.Label(panel, text=DESCRIPCIONES[clave], style="Secundario.TLabel",
                      font=FUENTE_PEQUENA).pack(anchor="w", padx=(24, 0))

        # ---------- 2. columnas ----------
        panel = ttk.LabelFrame(cuerpo, text="2. Columnas a incluir", padding=10)
        panel.grid(row=0, column=1, sticky="nsew", pady=(0, 10))
        self.cuaderno = ttk.Notebook(panel)
        self.cuaderno.pack(fill="both", expand=True)
        for clave in CATEGORIAS_EXPORTACION:
            pestana = ttk.Frame(self.cuaderno, padding=10)
            self.cuaderno.add(pestana, text=titulo_categoria(clave))
            self.vars_columna[clave] = {}
            for i, (col, encabezado) in enumerate(columnas_categoria(clave)):
                variable = tk.BooleanVar(value=True)
                self.vars_columna[clave][col] = variable
                ttk.Checkbutton(pestana, text=encabezado, variable=variable).grid(
                    row=i // 3, column=i % 3, sticky="w", padx=(0, 22), pady=3)
            botones = ttk.Frame(pestana)
            botones.grid(row=10, column=0, columnspan=3, sticky="w", pady=(10, 0))
            crear_boton(botones, "Todas", lambda c=clave: self._marcar(c, True),
                        pady=3).pack(side="left", padx=(0, 6))
            crear_boton(botones, "Ninguna", lambda c=clave: self._marcar(c, False),
                        pady=3, color="#6B7A8F", color_hover="#55647A").pack(side="left")

        # ---------- 3. filtros ----------
        panel = ttk.LabelFrame(cuerpo, text="3. Filtros", padding=10)
        panel.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        self.var_filtros = tk.BooleanVar(value=False)
        ttk.Checkbutton(panel, text="Respetar los filtros de la\npantalla «Personas»",
                        variable=self.var_filtros, command=self._actualizar_filtros
                        ).pack(anchor="w")
        self.lbl_filtros = ttk.Label(panel, text="", style="Secundario.TLabel",
                                     font=FUENTE_PEQUENA, wraplength=250, justify="left")
        self.lbl_filtros.pack(anchor="w", pady=(6, 0))

        # ---------- 4. formatos ----------
        panel = ttk.LabelFrame(cuerpo, text="4. Formato del archivo", padding=10)
        panel.grid(row=1, column=1, sticky="nsew")
        for clave, (nombre, _ext) in FORMATOS.items():
            variable = tk.BooleanVar(value=clave in FORMATOS_POR_DEFECTO)
            self.vars_formato[clave] = variable
            ttk.Checkbutton(panel, text=nombre, variable=variable).pack(anchor="w", pady=2)
        ttk.Label(
            panel, style="Secundario.TLabel", font=FUENTE_PEQUENA, wraplength=560,
            justify="left",
            text=("Google Docs: se genera un archivo .docx que podés subir a Google Drive "
                  "y abrir con Google Docs. La aplicación no se conecta a Google ni pide "
                  "tu cuenta. Con CSV se crea un archivo por cada categoría."),
        ).pack(anchor="w", pady=(8, 0))

        # ---------- acción ----------
        pie = ttk.Frame(cuerpo)
        pie.grid(row=2, column=0, columnspan=2, sticky="w", pady=(14, 0))
        crear_boton(pie, "Exportar", self.exportar, icono="exportar",
                    fuente=("", 12, "bold")).pack(side="left")

    # ---------- ayudas ----------
    def _marcar(self, clave, valor):
        for variable in self.vars_columna[clave].values():
            variable.set(valor)

    def _filtros_a_usar(self):
        return dict(self.app.filtros_personas) if self.var_filtros.get() else {}

    def _actualizar_filtros(self):
        filtros = self.app.filtros_personas
        texto = describir_filtros("personas", filtros)
        self.lbl_filtros.config(
            text=("Filtros actuales: " + texto) if texto else "No hay filtros activos en Personas.")

    def al_mostrar(self):
        if self.app.preseleccion_exportacion == "personas":
            # Se llegó desde «Exportar estos resultados» de la pantalla Personas.
            for clave, variable in self.vars_categoria.items():
                variable.set(clave == "personas")
            self.var_filtros.set(bool(describir_filtros("personas", self.app.filtros_personas)))
            self.app.preseleccion_exportacion = None
        self._actualizar_filtros()

    # ---------- exportación ----------
    def seleccion_actual(self):
        """Devuelve (categorías, formatos, columnas por categoría, filtros)."""
        categorias = [c for c in CATEGORIAS_EXPORTACION if self.vars_categoria[c].get()]
        formatos = [f for f in FORMATOS if self.vars_formato[f].get()]
        columnas = {c: [k for k, v in self.vars_columna[c].items() if v.get()]
                    for c in categorias}
        return categorias, formatos, columnas, self._filtros_a_usar()

    def exportar_a(self, carpeta):
        """Genera los archivos en la carpeta indicada y retorna sus rutas."""
        categorias, formatos, columnas, filtros = self.seleccion_actual()
        for c in categorias:
            if not columnas[c]:
                raise ErrorExportacion(
                    f"En «{titulo_categoria(c)}» no hay ninguna columna marcada.")
        return exportar(categorias, formatos, carpeta, columnas, filtros)

    def exportar(self):
        categorias, formatos, _columnas, _filtros = self.seleccion_actual()
        if not categorias:
            messagebox.showwarning("Sin selección", "Marcá al menos una categoría.")
            return
        if not formatos:
            messagebox.showwarning("Sin formato", "Marcá al menos un formato de archivo.")
            return
        carpeta = filedialog.askdirectory(title="Elegir carpeta de destino",
                                          initialdir=self.carpeta_inicial)
        if not carpeta:
            return
        self.carpeta_inicial = carpeta
        try:
            rutas = self.exportar_a(carpeta)
        except ErrorExportacion as error:
            messagebox.showerror("No se pudo exportar", str(error))
            self.mensaje(str(error).splitlines()[0], error=True)
            return
        except Exception as error:          # cualquier fallo inesperado se informa
            messagebox.showerror("Error de exportación", str(error))
            self.mensaje(f"Error de exportación: {error}", error=True)
            return
        nombres = "\n".join("• " + os.path.basename(r) for r in rutas)
        self.mensaje(f"Se generaron {len(rutas)} archivo(s) en {carpeta}")
        messagebox.showinfo("Exportación completada",
                            f"Se generaron {len(rutas)} archivo(s) en:\n{carpeta}\n\n{nombres}")
