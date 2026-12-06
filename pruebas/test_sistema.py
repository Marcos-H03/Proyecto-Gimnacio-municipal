"""Pruebas automáticas del sistema (usan bases temporales: NO tocan inscripciones.db).

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s pruebas -v
Las pruebas de interfaz se omiten solas si no hay Tkinter o pantalla disponible.
"""
import csv
import os
import py_compile
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import basededatos as bd          # noqa: E402
import operaciones as op          # noqa: E402
import exportacion as ex          # noqa: E402


def llenar(id_comision, cantidad, inicio):
    """Inscribe `cantidad` personas de prueba (DNI consecutivos desde `inicio`)."""
    for i in range(cantidad):
        dni = str(inicio + i)
        assert op.registrar_inscripcion_con_persona(
            id_comision, f"Nombre{i}", f"Apellido{i}", dni, "", "", "1990-01-01",
            "Calle 1", "Berisso"), f"no se pudo inscribir {dni}"


class BaseTemporal(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self.carpeta.cleanup)
        self.ruta_original = bd.ruta_bd
        bd.ruta_bd = os.path.join(self.carpeta.name, "prueba.db")
        self.addCleanup(setattr, bd, "ruta_bd", self.ruta_original)
        bd.crear_tablas()

    def crear_curso_y_comisiones(self, nombre, criterio, comisiones, total, sel):
        self.assertTrue(op.agregar_curso(nombre, criterio))
        id_curso = [c[0] for c in op.listar_cursos() if c[1] == nombre][0]
        ids = []
        for codigo in comisiones:
            self.assertTrue(op.agregar_comision(codigo, total, sel, id_curso))
            ids.append([c[0] for c in op.listar_comisiones() if c[1] == codigo][0])
        return id_curso, ids


class PruebasBasicas(BaseTemporal):
    def test_01_sintaxis_de_todos_los_archivos(self):
        for d, _, fs in os.walk(RAIZ):
            for f in fs:
                if f.endswith(".py"):
                    py_compile.compile(os.path.join(d, f), doraise=True)

    def test_02_conexion_y_tablas(self):
        c = bd.conectar()
        tablas = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        c.close()
        self.assertTrue({"Curso", "Comision", "Persona", "Inscripcion"} <= tablas)

    def test_03_alta_y_listado_de_personas(self):
        _, (c1,) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1"], 5, 3)
        self.assertTrue(op.registrar_inscripcion_con_persona(
            c1, "Ana", "Núñez", "12345678", "a@b.com", "221-555", "1990-05-05", "x", "Berisso"))
        self.assertEqual(len(op.listar_personas()), 1)
        # DNI repetido, DNI inválido: se rechazan y no queda nada a medias.
        self.assertIsNone(op.registrar_inscripcion_con_persona(
            c1, "Otra", "Persona", "12345678", "", "", "1990-01-01", "", ""))
        self.assertIsNone(op.registrar_inscripcion_con_persona(
            c1, "Otra", "Persona", "abc", "", "", "1990-01-01", "", ""))
        self.assertEqual(len(op.listar_personas()), 1)
        self.assertEqual(len(op.listar_inscripciones()), 1)

    def test_04_cursos_y_comisiones(self):
        id_curso, (c1,) = self.crear_curso_y_comisiones("Esgrima", "ORDEN", ["ESG-1"], 10, 5)
        self.assertEqual([c[1] for c in op.listar_cursos()], ["Esgrima"])
        self.assertFalse(op.agregar_curso("esgrima", "ORDEN"))        # duplicado
        self.assertFalse(op.agregar_comision("esg-1", 10, 5, id_curso))  # duplicado
        self.assertTrue(op.actualizar_comision(c1, "ESG-1", 12, 6, id_curso))
        self.assertEqual(op.listar_comisiones()[0][2:4], (12, 6))

    def test_05_inscripciones_cupo_cambio_y_baja(self):
        _, (a, b) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["A", "B"], 2, 1)
        llenar(a, 2, 30000000)
        self.assertIsNone(op.registrar_inscripcion_con_persona(
            a, "X", "Y", "30000009", "", "", "1990-01-01", "", ""))   # cupo lleno
        id_insc = op.listar_inscripciones()[0][0]
        self.assertTrue(op.actualizar_inscripcion(id_insc, b))
        self.assertTrue(op.eliminar_inscripcion(id_insc))
        self.assertEqual(len(op.listar_personas()), 1)    # la persona se elimina con su inscripción

    def test_06_reglas_natacion_y_gimnasia(self):
        _, nat = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1", "N2"], 30, 25)
        _, gim = self.crear_curso_y_comisiones("Gimnasia Artística", "ORDEN", ["G1", "G2"], 50, 30)
        for i, c in enumerate(nat):
            llenar(c, 30, 40000000 + i * 1000)
        for i, c in enumerate(gim):
            llenar(c, 50, 50000000 + i * 1000)
        est = op.obtener_estadisticas()
        self.assertEqual((est["inscriptos"], est["pendientes"], est["en_espera"]), (160, 160, 0))
        self.assertEqual(op.seleccionar_todas_las_comisiones(), 25 * 2 + 30 * 2)
        for fila in op.obtener_resumen_comisiones():
            codigo, insc, sel, espera = fila[2], fila[6], fila[7], fila[8]
            if codigo.startswith("N"):
                self.assertEqual((insc, sel, espera), (30, 25, 5), codigo)
            else:
                self.assertEqual((insc, sel, espera), (50, 30, 20), codigo)
        est = op.obtener_estadisticas()
        self.assertEqual((est["seleccionados"], est["en_espera"], est["pendientes"]), (110, 50, 0))
        self.assertEqual(op.seleccionar_todas_las_comisiones(), 0)   # no vuelve a seleccionar
        # ORDEN: gana el orden de llegada.
        elegidos = [f[0] for f in op.listar_inscripciones_detalle({"id_comision": gim[0]})
                    if f[2] == "Seleccionado"]
        todos = [f[0] for f in op.listar_inscripciones_detalle({"id_comision": gim[0]})]
        self.assertEqual(elegidos, todos[:30])

    def test_07_dashboard_coincide_con_la_base(self):
        _, (c1,) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1"], 10, 4)
        llenar(c1, 7, 60000000)
        op.seleccionar_comision(c1)
        est = op.obtener_estadisticas()
        c = sqlite3.connect(bd.ruta_bd)
        sql = lambda q: c.execute(q).fetchone()[0]
        self.assertEqual(est["cursos"], sql("SELECT COUNT(*) FROM Curso"))
        self.assertEqual(est["comisiones"], sql("SELECT COUNT(*) FROM Comision"))
        self.assertEqual(est["personas"], sql("SELECT COUNT(*) FROM Persona"))
        self.assertEqual(est["inscriptos"], sql("SELECT COUNT(*) FROM Inscripcion"))
        self.assertEqual(est["seleccionados"], sql("SELECT COUNT(*) FROM Inscripcion WHERE estado=1"))
        self.assertEqual(est["en_espera"] + est["pendientes"],
                         sql("SELECT COUNT(*) FROM Inscripcion WHERE estado=0"))
        self.assertEqual((est["seleccionados"], est["en_espera"], est["vacantes"]), (4, 3, 3))
        c.close()

    def test_08_busqueda_filtros_y_orden(self):
        _, (c1, c2) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["A", "B"], 10, 5)
        datos = [("María", "Núñez", "11111111", "Berisso", c1), ("Juan", "Pérez", "22222222", "la plata", c1),
                 ("Ana", "Nuñez", "33333333", "Berisso", c2)]
        for n, a, d, loc, c in datos:
            self.assertTrue(op.registrar_inscripcion_con_persona(c, n, a, d, "", "", "1990-01-01", "", loc))
        b = lambda **f: [p[1] for p in op.buscar_personas(f)]
        self.assertEqual(sorted(b(texto="nunez")), ["11111111", "33333333"])   # sin acentos
        self.assertEqual(b(texto="mar nu"), ["11111111"])                      # parcial, varias palabras
        self.assertEqual(b(texto="2222"), ["22222222"])                        # por DNI
        self.assertEqual(sorted(b(localidad="BERISSO")), ["11111111", "33333333"])
        self.assertEqual(b(id_comision=c2), ["33333333"])
        self.assertEqual(len(b(estado="Pendiente")), 3)
        self.assertEqual(b(texto="%"), [])                                     # comodín literal
        orden = lambda o: [p[1] for p in op.buscar_personas({}, o)]
        self.assertEqual(orden("DNI (mayor a menor)"), ["33333333", "22222222", "11111111"])
        self.assertEqual(orden("Nombre (A-Z)"), ["33333333", "22222222", "11111111"])
        self.assertEqual(op.listar_localidades(), ["Berisso", "la plata"])

    def test_09_exportaciones_todos_los_formatos(self):
        _, (c1,) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1"], 10, 4)
        llenar(c1, 7, 70000000)
        op.seleccionar_comision(c1)
        salida = os.path.join(self.carpeta.name, "out")
        os.mkdir(salida)
        todas = list(op.CATEGORIAS_EXPORTACION)
        rutas = ex.exportar(todas, ["pdf", "docx", "xlsx", "csv", "gdocs"], salida)
        ext = sorted(os.path.splitext(r)[1] for r in rutas)
        self.assertEqual(ext, [".csv"] * 6 + [".docx", ".docx", ".pdf", ".xlsx"])
        for r in rutas:
            self.assertGreater(os.path.getsize(r), 30, r)
        pdf = [r for r in rutas if r.endswith(".pdf")][0]
        self.assertEqual(open(pdf, "rb").read(5), b"%PDF-")
        import openpyxl, docx
        libro = openpyxl.load_workbook([r for r in rutas if r.endswith(".xlsx")][0])
        self.assertEqual(len(libro.sheetnames), 6)
        self.assertEqual(libro["Personas"].max_row, 4 + 7)       # 4 filas de cabecera + 7 personas
        doc = docx.Document([r for r in rutas if r.endswith("_GoogleDocs.docx")][0])
        self.assertEqual(len(doc.tables), 6)
        csv_p = [r for r in rutas if "Personas" in r and r.endswith(".csv")][0]
        filas = list(csv.reader(open(csv_p, encoding="utf-8-sig"), delimiter=";"))
        self.assertEqual(len(filas), 1 + 7)
        csv_e = [r for r in rutas if "Listas_de_espera" in r][0]
        self.assertEqual(len(list(csv.reader(open(csv_e, encoding="utf-8-sig"), delimiter=";"))), 1 + 3)

    def test_10_exportacion_respeta_columnas_filtros_y_errores(self):
        _, (c1,) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1"], 10, 4)
        llenar(c1, 5, 80000000)
        salida = os.path.join(self.carpeta.name, "o2")
        os.mkdir(salida)
        r = ex.exportar(["personas"], ["csv"], salida, {"personas": ["dni", "apellido"]},
                        {"texto": "Apellido3"})
        filas = list(csv.reader(open(r[0], encoding="utf-8-sig"), delimiter=";"))
        self.assertEqual(filas, [["DNI", "Apellido"], ["80000003", "Apellido3"]])
        with self.assertRaises(ex.ErrorExportacion):
            ex.exportar(["espera"], ["csv"], salida)                  # sin datos
        with self.assertRaises(ex.ErrorExportacion):
            ex.exportar([], ["csv"], salida)
        with self.assertRaises(ex.ErrorExportacion):
            ex.exportar(["personas"], [], salida)
        with self.assertRaises(ex.ErrorExportacion):
            ex.exportar(["personas"], ["csv"], os.path.join(salida, "no_existe"))

    def test_11_migracion_conserva_datos(self):
        ruta = os.path.join(self.carpeta.name, "vieja.db")
        c = sqlite3.connect(ruta)
        c.executescript("""
            CREATE TABLE Curso (id_curso INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, criterio TEXT NOT NULL);
            INSERT INTO Curso (nombre, criterio) VALUES ('Natación','SORTEO'),('natación','ORDEN');""")
        c.commit(); c.close()
        bd.ruta_bd = ruta
        bd.crear_tablas()          # hay un duplicado: el índice único se omite, los datos se respetan
        c = sqlite3.connect(ruta)
        self.assertEqual(c.execute("SELECT COUNT(*) FROM Curso").fetchone()[0], 2)
        self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], bd.VERSION_ESQUEMA)
        c.close()
        self.assertTrue(os.listdir(os.path.join(self.carpeta.name, "copias_de_seguridad")))


# ----------------------------------------------------------------------
# Interfaz gráfica (se omite si no hay Tkinter / pantalla)
# ----------------------------------------------------------------------
try:
    import tkinter
    _r = tkinter.Tk(); _r.destroy()
    HAY_PANTALLA = True
except Exception:
    HAY_PANTALLA = False


@unittest.skipUnless(HAY_PANTALLA, "No hay Tkinter o pantalla disponible")
class PruebasInterfaz(BaseTemporal):
    def setUp(self):
        super().setUp()
        _, (c1,) = self.crear_curso_y_comisiones("Natación", "SORTEO", ["N1"], 10, 4)
        llenar(c1, 6, 90000000)
        op.seleccionar_comision(c1)
        from interfaz import Aplicacion
        self.app = Aplicacion()
        self.addCleanup(self.app.destroy)
        self.app.update()

    def test_navegacion_panel_lateral(self):
        a = self.app
        self.assertFalse(a.menu.winfo_ismapped())          # Inicio: oculto
        for clave in ("cursos", "comisiones", "personas", "inscripciones",
                      "seleccion", "listados", "opciones", "acerca"):
            a.mostrar(clave); a.update()
            self.assertTrue(a.menu.winfo_ismapped(), clave)
        a.mostrar("inicio"); a.update()
        self.assertFalse(a.menu.winfo_ismapped())
        self.assertEqual(len([w for w in a.contenedor.winfo_children()]), 9)   # sin pantallas duplicadas

    def test_dashboard_muestra_datos_reales(self):
        inicio = self.app.paginas["inicio"]
        inicio.refrescar()
        est = op.obtener_estadisticas()
        for clave, etiqueta in inicio.etiquetas.items():
            self.assertEqual(etiqueta.cget("text"), str(est[clave]), clave)
        self.assertEqual((est["seleccionados"], est["en_espera"]), (4, 2))
        op.registrar_inscripcion_con_persona(1, "Nuevo", "Alta", "91000000", "", "", "1990-01-01", "", "")
        inicio.refrescar()
        self.assertEqual(inicio.etiquetas["inscriptos"].cget("text"), "7")   # se actualiza solo

    def test_busqueda_dinamica_en_personas(self):
        a = self.app
        a.mostrar("personas"); a.update()
        p = a.paginas["personas"]
        self.assertEqual(len(p.tabla.get_children()), 6)
        p.var_texto.set("apellido2"); a.update()
        a.after(400, a.quit); a.mainloop()                  # deja correr la pausa de búsqueda
        self.assertEqual(len(p.tabla.get_children()), 1)
        p.limpiar(); a.update()
        self.assertEqual(len(p.tabla.get_children()), 6)
        p.var_estado.set("En espera"); p.buscar()
        self.assertEqual(len(p.tabla.get_children()), 2)

    def test_todas_las_pantallas_cargan_y_exportar_desde_pantalla(self):
        a = self.app
        for clave in a.paginas:
            a.mostrar(clave); a.update()
        a.mostrar("personas"); a.paginas["personas"].var_texto.set("apellido1")
        a.paginas["personas"].exportar(); a.update()
        self.assertEqual(a.actual, "opciones")
        o = a.paginas["opciones"]
        for f in o.vars_formato.values():
            f.set(True)
        salida = os.path.join(self.carpeta.name, "gui"); os.mkdir(salida)
        rutas = o.exportar_a(salida)
        self.assertEqual(len(rutas), 5)
        import openpyxl
        hoja = openpyxl.load_workbook([r for r in rutas if r.endswith(".xlsx")][0]).active
        self.assertEqual(hoja.max_row, 4 + 1)               # el filtro «apellido1» dejó 1 persona


if __name__ == "__main__":
    unittest.main(verbosity=2)
