"""Carga personas ficticias hasta completar los cupos de cada comisión.

Uso:
    python cargar_datos_prueba.py

La carga es acumulativa e idempotente: solo agrega las personas que faltan
para alcanzar el cupo_total. No borra ni modifica registros existentes.
Todos los datos agregados están identificados como ficticios.
"""

from datetime import date
from basededatos import conectar

NOMBRES = [
    "Ana", "Bruno", "Camila", "Dante", "Elena", "Facundo", "Gabriela",
    "Hernan", "Ines", "Joaquin", "Karen", "Lautaro", "Malena", "Nicolas",
    "Olivia", "Pablo", "Rocio", "Santiago", "Tomas", "Valentina",
]
APELLIDOS = [
    "Acosta", "Benitez", "Cardozo", "Diaz", "Escobar", "Fernandez",
    "Gimenez", "Herrera", "Ibarra", "Juarez", "Lopez", "Martinez",
    "Navarro", "Ortega", "Pereyra", "Quiroga", "Ramirez", "Sosa",
    "Torres", "Vega",
]


def siguiente_dni(cursor, numero):
    """Busca un DNI de prueba de ocho dígitos que todavía no esté usado."""
    while True:
        dni = str(numero).zfill(8)
        existe = cursor.execute(
            "SELECT 1 FROM Persona WHERE dni = ?", (dni,)
        ).fetchone()
        if existe is None:
            return dni, numero + 1
        numero += 1


def cargar_datos_prueba():
    conexion = conectar()
    cursor = conexion.cursor()
    agregados = []

    try:
        cursor.execute("BEGIN")

        comisiones = cursor.execute("""
            SELECT id_comision, codigo, cupo_total
            FROM Comision
            ORDER BY id_comision
        """).fetchall()

        if not comisiones:
            raise RuntimeError(
                "No hay comisiones cargadas. Primero cree los cursos y comisiones."
            )

        numero_dni = 99000001
        indice_persona = 0

        for id_comision, codigo, cupo_total in comisiones:
            inscriptos = cursor.execute("""
                SELECT COUNT(*)
                FROM Inscripcion
                WHERE id_comision = ?
            """, (id_comision,)).fetchone()[0]

            faltantes = max(0, cupo_total - inscriptos)

            for _ in range(faltantes):
                dni, numero_dni = siguiente_dni(cursor, numero_dni)

                nombre = NOMBRES[indice_persona % len(NOMBRES)]
                apellido = APELLIDOS[
                    (indice_persona // len(NOMBRES)) % len(APELLIDOS)
                ]

                # Fechas ficticias variadas, siempre válidas para SQLite.
                anio = 1985 + (indice_persona % 24)
                mes = (indice_persona % 12) + 1
                dia = (indice_persona % 27) + 1
                fecha_nac = date(anio, mes, dia).isoformat()

                cursor.execute("""
                    INSERT INTO Persona
                    (dni, nombre, apellido, fecha_nac, direccion,
                     localidad, telefono, email)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    dni,
                    nombre,
                    apellido,
                    fecha_nac,
                    "DATO FICTICIO - PRUEBA",
                    "Berisso",
                    "0000000000",
                    f"persona.prueba{dni}@example.invalid",
                ))
                id_persona = cursor.lastrowid

                # estado=0: pendiente de selección / lista de espera.
                cursor.execute("""
                    INSERT INTO Inscripcion (estado, id_persona, id_comision)
                    VALUES (0, ?, ?)
                """, (id_persona, id_comision))

                indice_persona += 1

            agregados.append((codigo, inscriptos, faltantes, cupo_total))

        conexion.commit()

        print("\nCarga de datos ficticios finalizada.\n")
        for codigo, iniciales, nuevos, cupo in agregados:
            print(
                f"{codigo}: {iniciales} existentes + {nuevos} nuevos "
                f"= {iniciales + nuevos}/{cupo}"
            )

        total = cursor.execute(
            "SELECT COUNT(*) FROM Inscripcion"
        ).fetchone()[0]
        print(f"\nTotal de inscripciones: {total}")
        print("Los nuevos registros quedaron pendientes de selección (estado 0).")
        print("Ejecute la selección desde la pantalla correspondiente del sistema.")

    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


if __name__ == "__main__":
    cargar_datos_prueba()
