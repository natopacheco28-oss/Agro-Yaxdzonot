#!/usr/bin/env python3
"""Punto de entrada de Agro Yaxdzonot.

Uso en Windows (PowerShell o CMD):
    python run.py            (o: py run.py)
    python run.py --demo     crea datos de ejemplo para probar la aplicación

Requisitos: pip install -r requirements.txt
"""
import sys

from agroyaxdzonot.app import main


def main_con_opciones() -> int:
    if "--demo" in sys.argv:
        from agroyaxdzonot.demo import crear_datos_demo
        from agroyaxdzonot.db import bd
        mensaje = crear_datos_demo(bd())
        print(mensaje)
    return main()


if __name__ == "__main__":
    sys.exit(main_con_opciones())
