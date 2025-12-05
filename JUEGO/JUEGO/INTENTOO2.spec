# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['INTENTOO2.py'],
    pathex=[],
    binaries=[],
    datas=[('campeon.png', '.'), ('correcta.png', '.'), ('flor.png', '.'), ('flor_rosada.png', '.'), ('girasol.png', '.'), ('incorrecto.png', '.'), ('jardin.png', '.'), ('mariposa.png', '.'), ('mariquita.png', '.'), ('nivel2.png', '.'), ('nivel3.png', '.'), ('nivel4.png', '.'), ('orquidea.png', '.')],
    hiddenimports=['PIL', 'PIL.Image', 'PIL.ImageTk'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='INTENTOO2',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
