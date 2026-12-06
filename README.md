# Gimnasio Municipal de Berisso — Sistema de inscripciones (Versión 3)

Aplicación de escritorio en **Python + Tkinter + SQLite** para gestionar cursos, comisiones,
personas e inscripciones del Gimnasio Municipal de Berisso.

## Instalación y ejecución
1. Instalar **Python 3.10 o superior** (en Windows, con la opción *tcl/tk* tildada, que viene por defecto).
2. Abrir una terminal en esta carpeta e instalar las dependencias de exportación:
   `pip install -r requirements.txt`
3. Ejecutar: `python main.py`

La base de datos (`inscripciones.db`) viene incluida con los datos existentes. Si falta, se crea sola.
Sin las dependencias el sistema funciona igual; solo falla la exportación y avisa qué instalar.

## Qué incluye
- **Panel de control**: tarjetas con datos reales de SQLite (cursos, comisiones, personas, inscripciones,
  seleccionadas, en lista de espera, pendientes, cupos libres) y estado por comisión. Se actualiza solo.
- **Navegación**: el panel lateral está oculto en Inicio y aparece al entrar a una sección.
- **Personas**: búsqueda dinámica y parcial (nombre, apellido, DNI; sin distinguir mayúsculas ni acentos),
  filtros por curso, comisión, localidad y estado, y ordenamiento (también con clic en los encabezados).
- **Exportar**: Personas, Cursos, Comisiones, Inscripciones, Resultados de selección y Listas de espera,
  eligiendo columnas y respetando los filtros de Personas. Formatos: PDF, Word, Excel, CSV y Google Docs
  (un `.docx` para subir a Drive; no hay conexión con Google ni se piden credenciales).
- **Listados** con filtro por comisión y estado.

## Reglas de negocio (sin cambios)
- Natación (sorteo): 2 comisiones de 30; se seleccionan 25 por comisión y 5 quedan en lista de espera.
- Gimnasia Artística (orden de llegada): 2 comisiones de 50; se seleccionan 30 por comisión.
- Una persona no puede existir sin inscripción ni inscribirse más de una vez.

**Estados**: *Seleccionado* (estado 1); *Pendiente* (estado 0 y la selección de su comisión aún no completó
el cupo); *En espera* (estado 0 y el cupo de selección ya está completo). Se calcula con los datos reales,
sin cambiar el esquema de la base.

## Base de datos y seguridad
- En el primer arranque se aplica una migración que solo agrega índices (evita cursos y comisiones
  duplicados y acelera búsquedas). Antes se guarda una copia en `copias_de_seguridad/`. No se borra ni cambia ningún dato.
- Para usar otra base: variable de entorno `GM_DB_PATH`.

## Estructura
`main.py` (entrada) · `config.py` (colores/fuentes) · `basededatos.py` · `operaciones.py` (consultas y reglas) ·
`exportacion.py` · `interfaz.py` · `vistas/` (pantallas; `opciones.py` es la pantalla de exportación) ·
`recursos/iconos/` · `pruebas/` · `herramientas/generar_iconos.py` · `cargar_datos_prueba.py` (solo para pruebas).

## Generar el ejecutable (.exe)
1. `pip install pyinstaller`
2. `pyinstaller GimnasioMunicipalBerisso.spec`
3. El programa queda en `dist/GimnasioMunicipalBerisso.exe`.

La primera vez que se abre, el .exe copia la base `inscripciones.db` a su misma carpeta y desde ahí guarda todos los cambios,
así los datos se conservan al cerrar y volver a abrir el programa.

## Pruebas
`python -m unittest discover -s pruebas -v` (usan bases temporales; no tocan `inscripciones.db`).

## Nota sobre los datos
La base incluye 149 personas ficticias cargadas con `cargar_datos_prueba.py` (dirección «DATO FICTICIO - PRUEBA»).
Se conservaron por no borrar registros existentes; conviene quitarlas antes de usar el sistema con datos reales.
