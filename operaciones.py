# Importa herramientas para trabajar con fechas.
from datetime import datetime
# Importa la función que abre la conexión con la base de datos.
from basededatos import conectar, normalizar


# Define la función que realiza la operación indicada por su nombre.
def agregar_curso(nombre, criterio):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Agrega un curso y retorna True si la operación fue exitosa."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("INSERT INTO Curso (nombre, criterio) VALUES (?, ?)", (nombre, criterio))
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al agregar curso: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def listar_cursos():
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna todos los cursos registrados."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_curso, nombre, criterio FROM Curso ORDER BY id_curso")
        # Devuelve el resultado de la operación.
        return cursor.fetchall()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al listar cursos: {e}")
        # Devuelve el resultado de la operación.
        return []
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def agregar_comision(codigo, cupo_total, cupo_seleccion, id_curso):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Agrega una comisión asociada a un curso."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_curso FROM Curso WHERE id_curso = ?", (id_curso,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("El curso indicado no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Ejecuta la consulta SQL indicada.
        cursor.execute(
            # Ejecuta esta instrucción dentro del flujo del programa.
            "INSERT INTO Comision (codigo, cupo_total, cupo_seleccion, id_curso) VALUES (?, ?, ?, ?)",
            # Ejecuta esta instrucción dentro del flujo del programa.
            (codigo, cupo_total, cupo_seleccion, id_curso)
        # Ejecuta esta instrucción dentro del flujo del programa.
        )
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al agregar comisión: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def listar_comisiones():
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna todas las comisiones junto con el nombre del curso."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            SELECT c.id_comision, c.codigo, c.cupo_total, c.cupo_seleccion,
                   c.id_curso, cu.nombre
            FROM Comision AS c
            INNER JOIN Curso AS cu ON c.id_curso = cu.id_curso
            ORDER BY c.id_comision
        """)
        # Devuelve el resultado de la operación.
        return cursor.fetchall()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al listar comisiones: {e}")
        # Devuelve el resultado de la operación.
        return []
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def agregar_persona(nombre, apellido, dni, email, telefono, fecha_nac, direccion, localidad):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Agrega una persona y retorna su ID. Retorna None si falla."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            INSERT INTO Persona
            (nombre, apellido, dni, email, telefono, fecha_nac, direccion, localidad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (nombre, apellido, dni, email, telefono, fecha_nac, direccion, localidad))
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return cursor.lastrowid
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al agregar persona: {e}")
        # Devuelve el resultado de la operación.
        return None
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def buscar_persona_por_dni(dni):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Busca una persona por DNI y retorna su registro."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            SELECT id_persona, dni, nombre, apellido, fecha_nac,
                   direccion, localidad, telefono, email
            FROM Persona WHERE dni = ?
        """, (dni,))
        # Devuelve el resultado de la operación.
        return cursor.fetchone()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al buscar persona: {e}")
        # Devuelve el resultado de la operación.
        return None
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def agregar_inscripcion(id_persona, id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Registra una inscripción; una persona solo puede tener una."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_persona FROM Persona WHERE id_persona = ?", (id_persona,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("La persona no existe.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_comision, cupo_total FROM Comision WHERE id_comision = ?", (id_comision,))
        # Guarda los datos de la comisión encontrada.
        comision = cursor.fetchone()
        # Comprueba si se cumple la condición indicada.
        if comision is None:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión no existe.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_inscripcion FROM Inscripcion WHERE id_persona = ?", (id_persona,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is not None:
            # Muestra un mensaje o resultado en la consola.
            print("La persona ya posee una inscripción.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ?", (id_comision,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone()[0] >= comision[1]:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión ya alcanzó su cupo total.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("INSERT INTO Inscripcion (id_persona, id_comision) VALUES (?, ?)", (id_persona, id_comision))
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al agregar inscripción: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def listar_inscripciones():
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna las inscripciones con los datos principales."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            SELECT i.id_inscripcion, i.fecha_hora, i.estado, p.dni,
                   p.nombre, p.apellido, c.codigo, cu.nombre
            FROM Inscripcion AS i
            INNER JOIN Persona AS p ON i.id_persona = p.id_persona
            INNER JOIN Comision AS c ON i.id_comision = c.id_comision
            INNER JOIN Curso AS cu ON c.id_curso = cu.id_curso
            ORDER BY i.id_inscripcion
        """)
        # Devuelve el resultado de la operación.
        return cursor.fetchall()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al listar inscripciones: {e}")
        # Devuelve el resultado de la operación.
        return []
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def seleccionar_comision(id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Selecciona personas según el criterio del curso de la comisión."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            SELECT c.cupo_seleccion, cu.criterio
            FROM Comision AS c
            INNER JOIN Curso AS cu ON c.id_curso = cu.id_curso
            WHERE c.id_comision = ?
        """, (id_comision,))
        # Guarda los datos obtenidos de la consulta.
        datos = cursor.fetchone()
        # Comprueba si se cumple la condición indicada.
        if datos is None:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión no existe.")
            # Devuelve el resultado de la operación.
            return 0

        # Guarda la cantidad de cupos correspondiente.
        cupo_seleccion, criterio = datos
        # Cuenta las personas que ya fueron seleccionadas en esta comisión.
        cursor.execute(
            "SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ? AND estado = 1",
            (id_comision,)
        )
        # Calcula cuántos lugares de selección quedan libres.
        cupos_libres = cupo_seleccion - cursor.fetchone()[0]
        # Si ya se completó el cupo de selección, no se selecciona a nadie más.
        if cupos_libres <= 0:
            print("La comisión ya completó su cupo de selección.")
            return 0
        # Comprueba si se cumple la condición indicada.
        if criterio.upper() == "SORTEO":
            # Guarda la consulta SQL que se ejecutará.
            consulta = """
                SELECT id_inscripcion FROM Inscripcion
                WHERE id_comision = ? AND estado = 0
                ORDER BY RANDOM() LIMIT ?
            """
        # Ejecuta la alternativa cuando las condiciones anteriores no se cumplen.
        else:
            # Guarda la consulta SQL que se ejecutará.
            consulta = """
                SELECT id_inscripcion FROM Inscripcion
                WHERE id_comision = ? AND estado = 0
                ORDER BY id_inscripcion LIMIT ?
            """

        # Ejecuta la consulta SQL indicada.
        cursor.execute(consulta, (id_comision, cupos_libres))
        # Guarda las inscripciones elegidas por el criterio de selección.
        seleccionados = cursor.fetchall()
        # Comprueba si se cumple la condición indicada.
        if not seleccionados:
            # Muestra un mensaje o resultado en la consola.
            print("No hay personas pendientes de selección.")
            # Devuelve el resultado de la operación.
            return 0

        # Extrae los IDs de las inscripciones seleccionadas.
        ids = [registro[0] for registro in seleccionados]
        # Genera los marcadores necesarios para la consulta con varios IDs.
        placeholders = ",".join("?" for _ in ids)
        # Ejecuta la consulta SQL indicada.
        cursor.execute(
            # Asigna un valor a la variable correspondiente.
            f"UPDATE Inscripcion SET estado = 1 WHERE id_inscripcion IN ({placeholders})",
            # Ejecuta esta instrucción dentro del flujo del programa.
            ids
        # Ejecuta esta instrucción dentro del flujo del programa.
        )
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return len(ids)
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al realizar la selección: {e}")
        # Devuelve el resultado de la operación.
        return 0
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def listar_no_seleccionados(id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna las inscripciones que quedaron en lista de espera."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            SELECT i.id_inscripcion, p.dni, p.nombre, p.apellido
            FROM Inscripcion AS i
            INNER JOIN Persona AS p ON i.id_persona = p.id_persona
            WHERE i.id_comision = ? AND i.estado = 0
            ORDER BY i.id_inscripcion
        """, (id_comision,))
        # Devuelve el resultado de la operación.
        return cursor.fetchall()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al listar lista de espera: {e}")
        # Devuelve el resultado de la operación.
        return []
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def seleccionar_todas_las_comisiones():
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Realiza la selección de todas las comisiones existentes."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_comision FROM Comision ORDER BY id_comision")
        # Guarda la lista de comisiones disponibles.
        comisiones = cursor.fetchall()
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al obtener las comisiones: {e}")
        # Devuelve el resultado de la operación.
        return 0
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()

    # Inicializa o actualiza el acumulador de resultados.
    total = 0
    # Recorre cada elemento de la colección indicada.
    for comision in comisiones:
        # Acumula el resultado de la comisión actual.
        total += seleccionar_comision(comision[0])
    # Devuelve el resultado de la operación.
    return total


# ======================================================================
# FUNCIONES AUXILIARES
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def _eliminar_personas_sin_inscripcion(cursor):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Elimina las personas sin inscripción y retorna cuántas se eliminaron.

    Se usa con el cursor de una transacción ya abierta (no hace commit), para
    que el borrado de la inscripción y el de la persona se confirmen juntos.
    """
    # Borra toda persona que no figure en ninguna inscripción.
    cursor.execute("""
        DELETE FROM Persona
        WHERE id_persona NOT IN (SELECT id_persona FROM Inscripcion)
    """)
    # Devuelve la cantidad de personas eliminadas.
    return cursor.rowcount


# ======================================================================
# CURSOS: ACTUALIZAR Y ELIMINAR
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def actualizar_curso(id_curso, nombre, criterio):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Actualiza el nombre y el criterio de un curso. Retorna True si se actualizó."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Normaliza los datos recibidos.
        nombre = nombre.strip()
        # Normaliza el criterio a mayúsculas.
        criterio = criterio.strip().upper()
        # Comprueba que el nombre no esté vacío.
        if not nombre:
            # Muestra un mensaje o resultado en la consola.
            print("El nombre no puede estar vacío.")
            # Devuelve el resultado de la operación.
            return False
        # Comprueba que el criterio sea uno de los permitidos.
        if criterio not in ("SORTEO", "ORDEN"):
            # Muestra un mensaje o resultado en la consola.
            print("El criterio debe ser SORTEO u ORDEN.")
            # Devuelve el resultado de la operación.
            return False

        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute(
            # Ejecuta esta instrucción dentro del flujo del programa.
            "UPDATE Curso SET nombre = ?, criterio = ? WHERE id_curso = ?",
            # Ejecuta esta instrucción dentro del flujo del programa.
            (nombre, criterio, id_curso)
        # Ejecuta esta instrucción dentro del flujo del programa.
        )
        # Comprueba si no se modificó ninguna fila (el curso no existe).
        if cursor.rowcount == 0:
            # Muestra un mensaje o resultado en la consola.
            print("El curso indicado no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al actualizar curso: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def eliminar_curso(id_curso):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Elimina un curso junto con sus comisiones e inscripciones.

    Las personas que se queden sin ninguna inscripción también se eliminan,
    porque no puede haber personas sin inscripción en la base de datos.
    """
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_curso FROM Curso WHERE id_curso = ?", (id_curso,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("El curso indicado no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Borra el curso (las comisiones e inscripciones se borran en cascada).
        cursor.execute("DELETE FROM Curso WHERE id_curso = ?", (id_curso,))
        # Elimina las personas que quedaron sin inscripción.
        _eliminar_personas_sin_inscripcion(cursor)
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al eliminar curso: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# ======================================================================
# COMISIONES: ACTUALIZAR Y ELIMINAR
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def actualizar_comision(id_comision, codigo, cupo_total, cupo_seleccion, id_curso):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Actualiza los datos de una comisión. Retorna True si se actualizó."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Normaliza el código recibido.
        codigo = codigo.strip()
        # Comprueba que el código no esté vacío.
        if not codigo:
            # Muestra un mensaje o resultado en la consola.
            print("El código no puede estar vacío.")
            # Devuelve el resultado de la operación.
            return False
        # Comprueba que los cupos sean positivos.
        if cupo_total <= 0 or cupo_seleccion <= 0:
            # Muestra un mensaje o resultado en la consola.
            print("Los cupos deben ser mayores que cero.")
            # Devuelve el resultado de la operación.
            return False
        # Comprueba que el cupo de selección no supere al cupo total.
        if cupo_seleccion > cupo_total:
            # Muestra un mensaje o resultado en la consola.
            print("El cupo de selección no puede superar el cupo total.")
            # Devuelve el resultado de la operación.
            return False

        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_comision FROM Comision WHERE id_comision = ?", (id_comision,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión indicada no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_curso FROM Curso WHERE id_curso = ?", (id_curso,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("El curso indicado no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Cuenta las inscripciones que tiene actualmente la comisión.
        cursor.execute("SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ?", (id_comision,))
        # Guarda la cantidad de inscriptos actuales.
        inscriptos = cursor.fetchone()[0]
        # Impide bajar el cupo por debajo de las personas ya inscriptas.
        if cupo_total < inscriptos:
            # Muestra un mensaje o resultado en la consola.
            print(f"El cupo total no puede ser menor a las inscripciones actuales ({inscriptos}).")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("""
            UPDATE Comision
            SET codigo = ?, cupo_total = ?, cupo_seleccion = ?, id_curso = ?
            WHERE id_comision = ?
        """, (codigo, cupo_total, cupo_seleccion, id_curso, id_comision))
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al actualizar comisión: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def eliminar_comision(id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Elimina una comisión junto con sus inscripciones.

    Las personas que se queden sin ninguna inscripción también se eliminan,
    porque no puede haber personas sin inscripción en la base de datos.
    """
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_comision FROM Comision WHERE id_comision = ?", (id_comision,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión indicada no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Borra la comisión (las inscripciones se borran en cascada).
        cursor.execute("DELETE FROM Comision WHERE id_comision = ?", (id_comision,))
        # Elimina las personas que quedaron sin inscripción.
        _eliminar_personas_sin_inscripcion(cursor)
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al eliminar comisión: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# ======================================================================
# INSCRIPCIONES: ACTUALIZAR Y ELIMINAR
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def actualizar_inscripcion(id_inscripcion, id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Cambia una inscripción a otra comisión. Retorna True si se actualizó.

    Valida que la nueva comisión exista y tenga cupo. Como la selección de la
    persona correspondía a la comisión anterior, el estado vuelve a 0 (pendiente).
    """
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_comision FROM Inscripcion WHERE id_inscripcion = ?", (id_inscripcion,))
        # Guarda los datos de la inscripción encontrada.
        actual = cursor.fetchone()
        # Comprueba si se cumple la condición indicada.
        if actual is None:
            # Muestra un mensaje o resultado en la consola.
            print("La inscripción indicada no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Comprueba si la inscripción ya pertenece a esa comisión.
        if actual[0] == id_comision:
            # Muestra un mensaje o resultado en la consola.
            print("La inscripción ya pertenece a esa comisión.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT cupo_total FROM Comision WHERE id_comision = ?", (id_comision,))
        # Guarda los datos de la nueva comisión.
        comision = cursor.fetchone()
        # Comprueba si se cumple la condición indicada.
        if comision is None:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión indicada no existe.")
            # Devuelve el resultado de la operación.
            return False

        # Cuenta las inscripciones de la nueva comisión.
        cursor.execute("SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ?", (id_comision,))
        # Comprueba que la nueva comisión todavía tenga cupo.
        if cursor.fetchone()[0] >= comision[0]:
            # Muestra un mensaje o resultado en la consola.
            print("La comisión ya alcanzó su cupo total.")
            # Devuelve el resultado de la operación.
            return False

        # Ejecuta la consulta SQL indicada.
        cursor.execute(
            # Ejecuta esta instrucción dentro del flujo del programa.
            "UPDATE Inscripcion SET id_comision = ?, estado = 0 WHERE id_inscripcion = ?",
            # Ejecuta esta instrucción dentro del flujo del programa.
            (id_comision, id_inscripcion)
        # Ejecuta esta instrucción dentro del flujo del programa.
        )
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al actualizar inscripción: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def eliminar_inscripcion(id_inscripcion):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Elimina una inscripción y también a la persona, que se quedaría sin inscripción."""
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Ejecuta la consulta SQL indicada.
        cursor.execute("SELECT id_inscripcion FROM Inscripcion WHERE id_inscripcion = ?", (id_inscripcion,))
        # Comprueba si se cumple la condición indicada.
        if cursor.fetchone() is None:
            # Muestra un mensaje o resultado en la consola.
            print("La inscripción indicada no existe.")
            # Devuelve el resultado de la operación.
            return False
        # Borra la inscripción indicada.
        cursor.execute("DELETE FROM Inscripcion WHERE id_inscripcion = ?", (id_inscripcion,))
        # Elimina las personas que quedaron sin inscripción.
        _eliminar_personas_sin_inscripcion(cursor)
        # Confirma y guarda los cambios realizados en la base de datos.
        conexion.commit()
        # Devuelve el resultado de la operación.
        return True
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace los cambios de la transacción actual.
        conexion.rollback()
        # Muestra un mensaje o resultado en la consola.
        print(f"Error al eliminar inscripción: {e}")
        # Devuelve el resultado de la operación.
        return False
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# ======================================================================
# REGISTRO ATÓMICO: INSCRIPCIÓN + PERSONA
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def _validar_datos_persona(nombre, apellido, dni, email, telefono, fecha_nac):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna un mensaje de error si los datos no son válidos, o None si están bien."""
    # El nombre y el apellido son obligatorios.
    if not nombre or not apellido:
        return "El nombre y el apellido son obligatorios."
    # El DNI debe tener solo números (7 u 8 dígitos).
    if not dni.isdigit() or not 7 <= len(dni) <= 8:
        return "El DNI debe tener 7 u 8 dígitos numéricos."
    # El email es opcional, pero si se ingresa debe tener formato razonable.
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        return "El email no es válido."
    # El teléfono es opcional, pero si se ingresa solo puede tener números y símbolos comunes.
    if telefono and not all(c.isdigit() or c in "+-() " for c in telefono):
        return "El teléfono no es válido."
    # La fecha de nacimiento es obligatoria y debe tener formato YYYY-MM-DD.
    try:
        fecha = datetime.strptime(fecha_nac, "%Y-%m-%d")
    except ValueError:
        return "La fecha de nacimiento debe tener formato YYYY-MM-DD."
    # La fecha no puede ser futura.
    if fecha > datetime.now():
        return "La fecha de nacimiento no puede ser futura."
    # Todo correcto.
    return None


# Define la función que realiza la operación indicada por su nombre.
def registrar_inscripcion_con_persona(id_comision, nombre, apellido, dni, email,
                                      telefono, fecha_nac, direccion, localidad):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Registra la inscripción y la persona en una sola transacción.

    Garantiza que nunca quede una persona guardada sin inscripción: si algo
    falla (comisión llena, DNI repetido, error de base de datos) no se guarda
    nada. Retorna el ID de la inscripción creada o None si no se pudo registrar.
    """
    # Abre la conexión con la base de datos.
    conexion = conectar()
    # Inicia un bloque donde se controlan posibles errores.
    try:
        # Limpia los espacios de todos los datos recibidos.
        nombre, apellido, dni = nombre.strip(), apellido.strip(), dni.strip()
        email, telefono = email.strip(), telefono.strip()
        fecha_nac, direccion, localidad = fecha_nac.strip(), direccion.strip(), localidad.strip()
        # Valida los datos antes de tocar la base de datos.
        error = _validar_datos_persona(nombre, apellido, dni, email, telefono, fecha_nac)
        if error:
            print(error)
            return None

        # Crea un cursor para ejecutar consultas SQL.
        cursor = conexion.cursor()
        # Comprueba que la comisión exista y obtiene su cupo total.
        cursor.execute("SELECT cupo_total FROM Comision WHERE id_comision = ?", (id_comision,))
        comision = cursor.fetchone()
        if comision is None:
            print("La comisión no existe.")
            return None
        # Comprueba que la comisión tenga cupo disponible.
        cursor.execute("SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ?", (id_comision,))
        if cursor.fetchone()[0] >= comision[0]:
            print("La comisión ya alcanzó su cupo total.")
            return None
        # Como toda persona tiene inscripción, un DNI repetido implica que ya está inscripta.
        cursor.execute("SELECT id_persona FROM Persona WHERE dni = ?", (dni,))
        if cursor.fetchone() is not None:
            print("Ya existe una persona inscripta con ese DNI.")
            return None

        # Inserta la persona y su inscripción dentro de la misma transacción.
        cursor.execute("""
            INSERT INTO Persona
            (nombre, apellido, dni, email, telefono, fecha_nac, direccion, localidad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (nombre, apellido, dni, email, telefono, fecha_nac, direccion, localidad))
        id_persona = cursor.lastrowid
        cursor.execute("INSERT INTO Inscripcion (id_persona, id_comision) VALUES (?, ?)",
                       (id_persona, id_comision))
        id_inscripcion = cursor.lastrowid
        # Confirma ambos cambios a la vez.
        conexion.commit()
        return id_inscripcion
    # Captura cualquier error producido durante la operación.
    except Exception as e:
        # Deshace todo: ni la persona ni la inscripción quedan guardadas.
        conexion.rollback()
        print(f"Error al registrar la inscripción: {e}")
        return None
    # Ejecuta este bloque siempre, haya ocurrido un error o no.
    finally:
        # Cierra la conexión y libera los recursos utilizados.
        conexion.close()


# ======================================================================
# CONSULTAS DE APOYO Y DATOS INICIALES
# ======================================================================

# Define la función que realiza la operación indicada por su nombre.
def contar_inscriptos(id_comision):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna cuántas personas están inscriptas en una comisión."""
    conexion = conectar()
    try:
        return conexion.execute(
            "SELECT COUNT(*) FROM Inscripcion WHERE id_comision = ?", (id_comision,)
        ).fetchone()[0]
    except Exception as e:
        print(f"Error al contar inscriptos: {e}")
        return 0
    finally:
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def contar_inscripciones_curso(id_curso):
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Retorna cuántas inscripciones tiene un curso (en todas sus comisiones)."""
    conexion = conectar()
    try:
        return conexion.execute("""
            SELECT COUNT(*) FROM Inscripcion AS i
            INNER JOIN Comision AS c ON i.id_comision = c.id_comision
            WHERE c.id_curso = ?
        """, (id_curso,)).fetchone()[0]
    except Exception as e:
        print(f"Error al contar inscripciones: {e}")
        return 0
    finally:
        conexion.close()


# Define la función que realiza la operación indicada por su nombre.
def crear_cursos_iniciales():
    # Ejecuta esta instrucción dentro del flujo del programa.
    """Crea los cursos base del gimnasio si todavía no existen (no duplica)."""
    # Curso con selección por sorteo y curso con selección por orden de llegada.
    iniciales = (("Natación", "SORTEO"), ("Gimnasia Artística", "ORDEN"))
    conexion = conectar()
    try:
        for nombre, criterio in iniciales:
            existe = conexion.execute("SELECT 1 FROM Curso WHERE nombre = ?", (nombre,)).fetchone()
            if existe is None:
                conexion.execute("INSERT INTO Curso (nombre, criterio) VALUES (?, ?)", (nombre, criterio))
        conexion.commit()
    except Exception as e:
        conexion.rollback()
        print(f"Error al crear los cursos iniciales: {e}")
    finally:
        conexion.close()


# ======================================================================
# HERRAMIENTAS REUTILIZABLES
# ======================================================================


def listar_personas():
    """Lista las personas registradas, junto con el curso y la comisión."""
    conexion = conectar()
    try:
        return conexion.execute("""
            SELECT p.id_persona, p.dni, p.nombre, p.apellido, p.telefono, p.email,
                   cu.nombre, c.codigo
            FROM Persona p
            LEFT JOIN Inscripcion i ON i.id_persona = p.id_persona
            LEFT JOIN Comision c ON c.id_comision = i.id_comision
            LEFT JOIN Curso cu ON cu.id_curso = c.id_curso
            ORDER BY p.apellido, p.nombre
        """).fetchall()
    except Exception as e:
        print(f"Error al listar personas: {e}")
        return []
    finally:
        conexion.close()


def etiqueta_comision(comision):
    """Devuelve una etiqueta legible para un desplegable de comisiones."""
    return (
        f"{comision[0]} - {comision[5]} / {comision[1]} "
        f"({contar_inscriptos(comision[0])}/{comision[2]} inscriptos)"
    )


# ======================================================================
# ESTADOS DE UNA INSCRIPCIÓN
# ======================================================================
# En la base de datos el estado se guarda como 0 o 1:
#   estado = 1  -> «Seleccionado».
#   estado = 0  -> «Pendiente» mientras la selección de la comisión todavía no
#                  completó su cupo de selección, y «En espera» cuando ese cupo
#                  ya está completo (las personas que no entraron quedan en la
#                  lista de espera). No hace falta cambiar el esquema: el estado
#                  se deduce de los datos reales de cada comisión.

ESTADO_SELECCIONADO = "Seleccionado"
ESTADO_EN_ESPERA = "En espera"
ESTADO_PENDIENTE = "Pendiente"
ESTADO_SIN_INSCRIPCION = "Sin inscripción"
ESTADOS = (ESTADO_SELECCIONADO, ESTADO_EN_ESPERA, ESTADO_PENDIENTE)

# Fragmento SQL que calcula el estado legible. Requiere los alias:
#   i = Inscripcion  y  c = Comision.
SQL_ESTADO = f"""(CASE
    WHEN i.id_inscripcion IS NULL THEN '{ESTADO_SIN_INSCRIPCION}'
    WHEN i.estado = 1 THEN '{ESTADO_SELECCIONADO}'
    WHEN (SELECT COUNT(*) FROM Inscripcion s
          WHERE s.id_comision = i.id_comision AND s.estado = 1) >= c.cupo_seleccion
        THEN '{ESTADO_EN_ESPERA}'
    ELSE '{ESTADO_PENDIENTE}'
END)"""


def estado_legible(estado_numerico, seleccion_completa):
    """Versión en Python del cálculo de estado (para pantallas y pruebas)."""
    if estado_numerico == 1:
        return ESTADO_SELECCIONADO
    return ESTADO_EN_ESPERA if seleccion_completa else ESTADO_PENDIENTE


# ======================================================================
# DASHBOARD: ESTADÍSTICAS REALES
# ======================================================================

def obtener_estadisticas():
    """Devuelve los indicadores del panel principal, calculados desde SQLite.

    Claves: cursos, comisiones, personas, inscriptos, vacantes, seleccionados,
    en_espera y pendientes. («inscripciones» es un alias de «inscriptos».)
    """
    conexion = conectar()
    try:
        cursos = conexion.execute("SELECT COUNT(*) FROM Curso").fetchone()[0]
        comisiones = conexion.execute("SELECT COUNT(*) FROM Comision").fetchone()[0]
        personas = conexion.execute("SELECT COUNT(*) FROM Persona").fetchone()[0]
        inscriptos = conexion.execute("SELECT COUNT(*) FROM Inscripcion").fetchone()[0]
        vacantes = conexion.execute("""
            SELECT COALESCE(SUM(
                CASE WHEN c.cupo_total > x.cantidad
                     THEN c.cupo_total - x.cantidad ELSE 0 END
            ), 0)
            FROM Comision c
            LEFT JOIN (
                SELECT id_comision, COUNT(*) AS cantidad
                FROM Inscripcion GROUP BY id_comision
            ) x ON x.id_comision = c.id_comision
        """).fetchone()[0]
        por_estado = dict(conexion.execute(f"""
            SELECT {SQL_ESTADO}, COUNT(*)
            FROM Inscripcion i
            JOIN Comision c ON c.id_comision = i.id_comision
            GROUP BY 1
        """).fetchall())
        return {
            "cursos": cursos, "comisiones": comisiones,
            "personas": personas, "inscriptos": inscriptos,
            "inscripciones": inscriptos, "vacantes": vacantes,
            "seleccionados": por_estado.get(ESTADO_SELECCIONADO, 0),
            "en_espera": por_estado.get(ESTADO_EN_ESPERA, 0),
            "pendientes": por_estado.get(ESTADO_PENDIENTE, 0),
        }
    finally:
        conexion.close()


def obtener_resumen_comisiones():
    """Una fila por comisión con sus cupos y la cantidad de personas por estado.

    Cada fila: (id, curso, codigo, criterio, cupo_total, cupo_seleccion,
                inscriptos, seleccionados, en_espera, pendientes, vacantes)
    """
    conexion = conectar()
    try:
        filas = conexion.execute("""
            SELECT c.id_comision, cu.nombre, c.codigo, cu.criterio,
                   c.cupo_total, c.cupo_seleccion,
                   COUNT(i.id_inscripcion),
                   COALESCE(SUM(i.estado = 1), 0)
            FROM Comision c
            JOIN Curso cu ON cu.id_curso = c.id_curso
            LEFT JOIN Inscripcion i ON i.id_comision = c.id_comision
            GROUP BY c.id_comision
            ORDER BY cu.nombre, c.codigo
        """).fetchall()
        resumen = []
        for (id_c, curso, codigo, criterio, total, cupo_sel,
             inscriptos, seleccionados) in filas:
            sin_seleccionar = inscriptos - seleccionados
            completa = seleccionados >= cupo_sel
            resumen.append((
                id_c, curso, codigo, criterio, total, cupo_sel, inscriptos,
                seleccionados,
                sin_seleccionar if completa else 0,       # en espera
                0 if completa else sin_seleccionar,       # pendientes
                max(total - inscriptos, 0),               # vacantes
            ))
        return resumen
    finally:
        conexion.close()


# ======================================================================
# BÚSQUEDA, FILTROS Y ORDENAMIENTO
# ======================================================================

# Opciones de ordenamiento: etiqueta que ve la persona -> cláusula ORDER BY.
# (Son fijas: nunca se arma SQL con texto escrito por la persona.)
ORDENES_PERSONAS = {
    "Apellido (A-Z)": "norm(p.apellido), norm(p.nombre), p.id_persona",
    "Apellido (Z-A)": "norm(p.apellido) DESC, norm(p.nombre) DESC, p.id_persona",
    "Nombre (A-Z)": "norm(p.nombre), norm(p.apellido), p.id_persona",
    "Nombre (Z-A)": "norm(p.nombre) DESC, norm(p.apellido) DESC, p.id_persona",
    "DNI (menor a mayor)": "CAST(p.dni AS INTEGER), p.id_persona",
    "DNI (mayor a menor)": "CAST(p.dni AS INTEGER) DESC, p.id_persona",
    "Inscripción (más reciente)": "i.id_inscripcion DESC",
    "Inscripción (más antigua)": "i.id_inscripcion",
}
ORDEN_PERSONAS_POR_DEFECTO = "Apellido (A-Z)"

# Columnas de la tabla de personas (clave, título, ancho).
_FROM_PERSONAS = """
    FROM Persona p
    LEFT JOIN Inscripcion i ON i.id_persona = p.id_persona
    LEFT JOIN Comision c ON c.id_comision = i.id_comision
    LEFT JOIN Curso cu ON cu.id_curso = c.id_curso
"""


def _escapar_like(texto):
    """Escapa los comodines de LIKE para que «%» y «_» se busquen literalmente."""
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _condiciones(filtros, usar):
    """Arma el WHERE (con parámetros) a partir de un diccionario de filtros.

    filtros: {"texto", "id_curso", "id_comision", "localidad", "estado"}
    usar:    claves de filtro que corresponde aplicar en cada consulta.
    Retorna (lista_de_condiciones, lista_de_parametros).
    """
    filtros = filtros or {}
    condiciones, parametros = [], []

    if "texto" in usar:
        # Cada palabra escrita debe aparecer en nombre, apellido o DNI
        # (búsqueda parcial, sin distinguir mayúsculas ni acentos).
        for palabra in normalizar(filtros.get("texto") or "").split():
            patron = f"%{_escapar_like(palabra)}%"
            condiciones.append(
                "(norm(p.nombre) LIKE ? ESCAPE '\\' "
                "OR norm(p.apellido) LIKE ? ESCAPE '\\' "
                "OR p.dni LIKE ? ESCAPE '\\')"
            )
            parametros += [patron, patron, patron]
    if "id_curso" in usar and filtros.get("id_curso"):
        condiciones.append("cu.id_curso = ?")
        parametros.append(int(filtros["id_curso"]))
    if "id_comision" in usar and filtros.get("id_comision"):
        condiciones.append("c.id_comision = ?")
        parametros.append(int(filtros["id_comision"]))
    if "localidad" in usar and normalizar(filtros.get("localidad")):
        condiciones.append("norm(p.localidad) = ?")
        parametros.append(normalizar(filtros["localidad"]))
    if "estado" in usar and filtros.get("estado") in ESTADOS:
        condiciones.append(f"{SQL_ESTADO} = ?")
        parametros.append(filtros["estado"])
    return condiciones, parametros


def buscar_personas(filtros=None, orden=ORDEN_PERSONAS_POR_DEFECTO):
    """Busca personas con filtros combinables y las devuelve ordenadas.

    filtros: diccionario opcional con las claves
        texto        -> parte del nombre, apellido o DNI (varias palabras = todas)
        id_curso     -> solo personas inscriptas en ese curso
        id_comision  -> solo personas inscriptas en esa comisión
        localidad    -> localidad exacta (sin distinguir mayúsculas ni acentos)
        estado       -> «Seleccionado», «En espera» o «Pendiente»
    orden: una de las claves de ORDENES_PERSONAS.

    Cada fila: (id_persona, dni, nombre, apellido, telefono, email, localidad,
                curso, comision, estado)
    """
    condiciones, parametros = _condiciones(
        filtros, ("texto", "id_curso", "id_comision", "localidad", "estado"))
    donde = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""
    clausula_orden = ORDENES_PERSONAS.get(orden, ORDENES_PERSONAS[ORDEN_PERSONAS_POR_DEFECTO])
    conexion = conectar()
    try:
        return conexion.execute(f"""
            SELECT p.id_persona, p.dni, p.nombre, p.apellido, p.telefono,
                   p.email, p.localidad, cu.nombre, c.codigo, {SQL_ESTADO}
            {_FROM_PERSONAS}
            {donde}
            ORDER BY {clausula_orden}
        """, parametros).fetchall()
    except Exception as e:
        print(f"Error al buscar personas: {e}")
        return []
    finally:
        conexion.close()


def listar_localidades():
    """Localidades distintas cargadas (sin repetir «Berisso» y «berisso»)."""
    conexion = conectar()
    try:
        filas = conexion.execute("""
            SELECT MIN(TRIM(localidad)) FROM Persona
            WHERE TRIM(COALESCE(localidad, '')) <> ''
            GROUP BY norm(localidad)
            ORDER BY norm(MIN(TRIM(localidad)))
        """).fetchall()
        return [f[0] for f in filas]
    except Exception as e:
        print(f"Error al listar localidades: {e}")
        return []
    finally:
        conexion.close()


def listar_inscripciones_detalle(filtros=None):
    """Inscripciones con su estado legible (Seleccionado / En espera / Pendiente).

    Cada fila: (id_inscripcion, fecha_hora, estado, dni, nombre, apellido,
                codigo_comision, curso)
    Acepta los filtros id_curso, id_comision y estado.
    """
    condiciones, parametros = _condiciones(filtros, ("id_curso", "id_comision", "estado"))
    donde = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""
    conexion = conectar()
    try:
        return conexion.execute(f"""
            SELECT i.id_inscripcion, i.fecha_hora, {SQL_ESTADO}, p.dni,
                   p.nombre, p.apellido, c.codigo, cu.nombre
            FROM Inscripcion i
            JOIN Persona p ON p.id_persona = i.id_persona
            JOIN Comision c ON c.id_comision = i.id_comision
            JOIN Curso cu ON cu.id_curso = c.id_curso
            {donde}
            ORDER BY i.id_inscripcion
        """, parametros).fetchall()
    except Exception as e:
        print(f"Error al listar inscripciones: {e}")
        return []
    finally:
        conexion.close()


# ======================================================================
# EXPORTACIÓN: CATÁLOGO DE CATEGORÍAS Y COLUMNAS
# ======================================================================
# Cada categoría define su origen de datos, las columnas disponibles
# (clave, encabezado, expresión SQL), qué filtros admite y su orden.

_CATALOGO = {
    "personas": {
        "titulo": "Personas",
        "desde": _FROM_PERSONAS,
        "filtros": ("texto", "id_curso", "id_comision", "localidad", "estado"),
        "orden": "norm(p.apellido), norm(p.nombre), p.id_persona",
        "columnas": (
            ("id", "ID", "p.id_persona"),
            ("dni", "DNI", "p.dni"),
            ("nombre", "Nombre", "p.nombre"),
            ("apellido", "Apellido", "p.apellido"),
            ("fecha_nac", "Fecha nacimiento", "p.fecha_nac"),
            ("direccion", "Dirección", "p.direccion"),
            ("localidad", "Localidad", "p.localidad"),
            ("telefono", "Teléfono", "p.telefono"),
            ("email", "Email", "p.email"),
            ("curso", "Curso", "cu.nombre"),
            ("comision", "Comisión", "c.codigo"),
            ("estado", "Estado", SQL_ESTADO),
        ),
    },
    "cursos": {
        "titulo": "Cursos",
        "desde": "FROM Curso cu",
        "filtros": ("id_curso",),
        "orden": "cu.id_curso",
        "columnas": (
            ("id", "ID", "cu.id_curso"),
            ("nombre", "Nombre", "cu.nombre"),
            ("criterio", "Criterio", "cu.criterio"),
            ("comisiones", "Comisiones",
             "(SELECT COUNT(*) FROM Comision x WHERE x.id_curso = cu.id_curso)"),
            ("inscriptos", "Inscriptos",
             "(SELECT COUNT(*) FROM Inscripcion x JOIN Comision y "
             "ON y.id_comision = x.id_comision WHERE y.id_curso = cu.id_curso)"),
        ),
    },
    "comisiones": {
        "titulo": "Comisiones",
        "desde": "FROM Comision c JOIN Curso cu ON cu.id_curso = c.id_curso",
        "filtros": ("id_curso", "id_comision"),
        "orden": "c.id_comision",
        "columnas": (
            ("id", "ID", "c.id_comision"),
            ("codigo", "Código", "c.codigo"),
            ("cupo_total", "Cupo total", "c.cupo_total"),
            ("cupo_seleccion", "Cupo selección", "c.cupo_seleccion"),
            ("id_curso", "ID curso", "c.id_curso"),
            ("curso", "Curso", "cu.nombre"),
            ("inscriptos", "Inscriptos",
             "(SELECT COUNT(*) FROM Inscripcion x WHERE x.id_comision = c.id_comision)"),
            ("seleccionados", "Seleccionados",
             "(SELECT COUNT(*) FROM Inscripcion x "
             "WHERE x.id_comision = c.id_comision AND x.estado = 1)"),
            ("vacantes", "Cupos libres",
             "MAX(c.cupo_total - (SELECT COUNT(*) FROM Inscripcion x "
             "WHERE x.id_comision = c.id_comision), 0)"),
        ),
    },
    "inscripciones": {
        "titulo": "Inscripciones",
        "desde": """FROM Inscripcion i
                    JOIN Persona p ON p.id_persona = i.id_persona
                    JOIN Comision c ON c.id_comision = i.id_comision
                    JOIN Curso cu ON cu.id_curso = c.id_curso""",
        "filtros": ("texto", "id_curso", "id_comision", "localidad", "estado"),
        "orden": "i.id_inscripcion",
        "columnas": (
            ("id", "ID", "i.id_inscripcion"),
            ("fecha", "Fecha", "i.fecha_hora"),
            ("estado", "Estado", SQL_ESTADO),
            ("dni", "DNI", "p.dni"),
            ("nombre", "Nombre", "p.nombre"),
            ("apellido", "Apellido", "p.apellido"),
            ("comision", "Comisión", "c.codigo"),
            ("curso", "Curso", "cu.nombre"),
        ),
    },
    "seleccionados": {
        "titulo": "Resultados de selección",
        "desde": """FROM Inscripcion i
                    JOIN Persona p ON p.id_persona = i.id_persona
                    JOIN Comision c ON c.id_comision = i.id_comision
                    JOIN Curso cu ON cu.id_curso = c.id_curso""",
        "filtros": ("texto", "id_curso", "id_comision", "localidad"),
        "fijo": "i.estado = 1",
        "orden": "norm(cu.nombre), norm(c.codigo), norm(p.apellido), norm(p.nombre)",
        "columnas": (
            ("curso", "Curso", "cu.nombre"),
            ("comision", "Comisión", "c.codigo"),
            ("dni", "DNI", "p.dni"),
            ("apellido", "Apellido", "p.apellido"),
            ("nombre", "Nombre", "p.nombre"),
            ("criterio", "Criterio", "cu.criterio"),
            ("fecha", "Fecha de inscripción", "i.fecha_hora"),
        ),
    },
    "espera": {
        "titulo": "Listas de espera",
        "desde": """FROM Inscripcion i
                    JOIN Persona p ON p.id_persona = i.id_persona
                    JOIN Comision c ON c.id_comision = i.id_comision
                    JOIN Curso cu ON cu.id_curso = c.id_curso""",
        "filtros": ("texto", "id_curso", "id_comision", "localidad"),
        "fijo": f"{SQL_ESTADO} = '{ESTADO_EN_ESPERA}'",
        "orden": "norm(cu.nombre), norm(c.codigo), i.id_inscripcion",
        "columnas": (
            ("curso", "Curso", "cu.nombre"),
            ("comision", "Comisión", "c.codigo"),
            ("puesto", "N° en lista",
             "(SELECT COUNT(*) FROM Inscripcion x WHERE x.id_comision = i.id_comision "
             "AND x.estado = 0 AND x.id_inscripcion <= i.id_inscripcion)"),
            ("dni", "DNI", "p.dni"),
            ("apellido", "Apellido", "p.apellido"),
            ("nombre", "Nombre", "p.nombre"),
            ("telefono", "Teléfono", "p.telefono"),
            ("email", "Email", "p.email"),
        ),
    },
}

CATEGORIAS_EXPORTACION = tuple(_CATALOGO)          # orden de presentación


def titulo_categoria(clave):
    """Nombre legible de una categoría de exportación."""
    return _CATALOGO[clave]["titulo"]


def columnas_categoria(clave):
    """Lista de (clave, encabezado) de las columnas disponibles de una categoría."""
    return [(k, enc) for k, enc, _ in _CATALOGO[clave]["columnas"]]


def filtros_aplicables(clave):
    """Claves de filtro que una categoría de exportación sabe respetar."""
    return _CATALOGO[clave]["filtros"]


def obtener_datos_exportacion(tabla, columnas=None, filtros=None):
    """Obtiene título, encabezados y filas de una categoría para exportar.

    tabla:    clave de CATEGORIAS_EXPORTACION (personas, cursos, comisiones,
              inscripciones, seleccionados, espera).
    columnas: claves de las columnas a incluir (por defecto, todas).
    filtros:  diccionario de filtros (se aplican solo los que la categoría admite).
    Retorna (titulo, encabezados, filas).
    """
    if tabla not in _CATALOGO:
        raise ValueError("Tabla de exportación no permitida.")
    definicion = _CATALOGO[tabla]
    disponibles = {k: (enc, sql) for k, enc, sql in definicion["columnas"]}
    elegidas = [k for k, _, _ in definicion["columnas"]
                if columnas is None or k in columnas]
    if not elegidas:
        raise ValueError("Elegí al menos una columna para exportar.")

    condiciones, parametros = _condiciones(filtros, definicion["filtros"])
    if definicion.get("fijo"):
        condiciones.insert(0, definicion["fijo"])
    donde = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""
    seleccion = ", ".join(disponibles[k][1] for k in elegidas)

    conexion = conectar()
    try:
        filas = conexion.execute(f"""
            SELECT {seleccion}
            {definicion['desde']}
            {donde}
            ORDER BY {definicion['orden']}
        """, parametros).fetchall()
        return definicion["titulo"], [disponibles[k][0] for k in elegidas], filas
    finally:
        conexion.close()
