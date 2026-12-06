"""Punto de entrada del Sistema de Inscripción del Gimnasio Municipal."""

from basededatos import crear_tablas
from interfaz import crear_ventana_principal


def main():
    # 1. Preparar la base de datos (si no existe, se crea vacía).
    crear_tablas()
    # 2. Abrir la interfaz gráfica.
    crear_ventana_principal()


if __name__ == "__main__":
    main()
