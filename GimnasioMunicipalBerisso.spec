# -*- mode: python ; coding: utf-8 -*-
# Generar el .exe con:  pyinstaller GimnasioMunicipalBerisso.spec
a = Analysis(
    ['main.py'],
    datas=[('recursos', 'recursos'), ('inscripciones.db', '.')],
    hiddenimports=[],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name='GimnasioMunicipalBerisso',
    console=False,
)
