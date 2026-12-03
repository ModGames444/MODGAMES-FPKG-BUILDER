from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
WORK = ROOT / "build_pyinstaller"
NAME = "MODGAMES_FPKG_BUILDER"
ENTRY = ROOT / "app.py"
ICON = ROOT / "assets" / "modgames.ico"
SPEC = WORK / f"{NAME}.spec"


def ensure_build_dependencies() -> None:
    required = {"PyInstaller": "PyInstaller>=6.22.3", "PySide6": "PySide6>=6.6"}
    missing = [spec for mod, spec in required.items() if importlib.util.find_spec(mod) is None]
    if not missing:
        return
    print("\n[Dependencias] Instalando:", ", ".join(missing))
    subprocess.run([sys.executable, "-m", "pip", "install", *missing], cwd=ROOT, check=True)
    importlib.invalidate_caches()


def require(path: Path, desc: str) -> None:
    if not path.exists():
        raise SystemExit(f"Falta {desc}: {path}")


def q(value) -> str:
    return repr(str(value))


def write_spec() -> Path:
    WORK.mkdir(parents=True, exist_ok=True)
    # The fpkg engine (fpkg-cli + libs) is NOT bundled here: it is published
    # separately and dropped into the engine/ folder next to the app, or picked
    # from the UI. We only bundle the engine/ folder if the user already filled it.
    engine_data = f"    ({q(ROOT / 'engine')}, \"engine\"),\n" if any((ROOT / 'engine').glob('*')) else ""
    content = f'''# -*- mode: python ; coding: utf-8 -*-
ROOT = {q(ROOT)}

hiddenimports = [
    "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtQml", "PySide6.QtWidgets",
    "fpkg_pipeline",
]

datas = [
    ({q(ROOT / 'qml')}, "qml"),
    ({q(ROOT / 'assets')}, "assets"),
{engine_data}]

a = Analysis(
    [{q(ENTRY)}],
    pathex=[ROOT], binaries=[], datas=datas, hiddenimports=hiddenimports,
    hookspath=[], hooksconfig={{}}, runtime_hooks=[],
    excludes=["PyQt5", "PyQt6", "PySide2"], noarchive=False, optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name={NAME!r}, debug=False, bootloader_ignore_signals=False, strip=False,
    upx=False, upx_exclude=[], runtime_tmpdir=None, console=False,
    disable_windowed_traceback=False, argv_emulation=False, target_arch=None,
    codesign_identity=None, entitlements_file=None, icon={q(ICON)},
)
'''
    SPEC.write_text(content, encoding="utf-8")
    return SPEC


def main() -> int:
    ensure_build_dependencies()
    require(ENTRY, "app.py")
    require(ICON, "icono")
    require(ROOT / "qml" / "Main.qml", "interfaz QML")

    shutil.rmtree(DIST, ignore_errors=True)
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.rmtree(ROOT / "build", ignore_errors=True)
    DIST.mkdir(parents=True, exist_ok=True)

    spec = write_spec()
    print("=" * 72)
    print("MODGAMES FPKG Builder - PyInstaller ONEFILE")
    print("=" * 72)
    print("Python:", sys.executable)
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm",
                    "--distpath", str(DIST), "--workpath", str(WORK), str(spec)],
                   cwd=ROOT, check=True)

    final_exe = DIST / f"{NAME}.exe"
    if not final_exe.is_file():
        raise SystemExit("La compilación terminó pero no se encontró el EXE.")
    print("\nOK ->", final_exe, f"({final_exe.stat().st_size / (1024*1024):.2f} MiB)")
    print("Recuerda: coloca el motor fpkg-cli en la carpeta engine\\ junto al EXE, "
          "o selecciónalo desde la app.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
