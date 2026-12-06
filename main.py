"""Punto de entrada del Sistema de Inscripción del Gimnasio Municipal."""

from basededatos import crear_tablas
from operaciones import crear_cursos_iniciales
from interfaz import crear_ventana_principal


def main():
    # 1. Preparar la base de datos.
    crear_tablas()
    # 2. Cargar cursos iniciales solo si todavía no existen.
    crear_cursos_iniciales()
    # 3. Abrir la interfaz gráfica.
    crear_ventana_principal()


if __name__ == "__main__":
    main()
