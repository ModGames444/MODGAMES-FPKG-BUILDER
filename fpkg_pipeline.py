"""MODGAMES FPKG Builder — engine driver.

This is a thin, isolated layer over the PSVIETHOA fpkg engine. It does NOT
reimplement any fpkg logic: it drives the project's own headless CLI
(`fpkg-cli`, the `build` / `inspect` / `verify` verbs) through subprocess and
maps its output onto our UI (progress, ETA, log, disk-full).

Everything engine-specific — where the CLI lives and which flags each build
option maps to — is kept here, so if a flag needs adjusting after the first
on-device test it is one file to touch.

CLI reference used (from the repo):
  fpkg-cli --lang en build --source <dir|img|gp5> --output <dir>
           [--content-id X] [--title "..."] [--version 01.00]
           [--kind app|homebrew|dlc] [--image plaintext|native]
           [--no-sony-sdk]           # use the built-in LibProsperoPkg engine
           [--threads N] [--sha256]
  fpkg-cli --lang en inspect <source>
  fpkg-cli --lang en verify  <file.pkg>

Progress (when stdout is redirected, i.e. always here) is printed as:
  [████░░░░] 42.5% · <phase> 70% · elapsed 1:23 · ~0:45 left · 12 MB/s
"""
from __future__ import annotations

from collections import deque
import errno
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
from typing import Callable

HERE = Path(__file__).resolve().parent
FROZEN = bool(getattr(sys, "frozen", False))
APP_DIR = Path(sys.executable).resolve().parent if FROZEN else HERE
CONFIG_PATH = Path.home() / ".modgames_fpkg.json"

Progress = Callable[[float, str], None]
Log = Callable[[str], None]
Metrics = Callable[[dict], None]

EXE_NAME = "fpkg-cli.exe" if os.name == "nt" else "fpkg-cli"
# The engine is a Windows build, so accept the .exe name on any OS the UI runs on.
EXE_NAMES = ("fpkg-cli.exe", "fpkg-cli")

# [bar] 42.5% · phase 70% · elapsed ...   -> group 1 overall %, group 2 phase
_PROGRESS = re.compile(r"\]\s*(?P<pct>[\d.]+)\s*%\s*·\s*(?P<phase>.+?)\s+\d+\s*%\s*·")
_CONTENT_ID = re.compile(r"\b([A-Z]{2}\d{4}-[A-Z]{4}\d{5}_00-[A-Za-z0-9]{16})\b")
_VERSION = re.compile(r"\b(\d{2}\.\d{2})\b")
_TITLE = re.compile(r'title\s+"([^"]+)"', re.IGNORECASE)

# Compression presets exposed by the CLI (`--preset`). Valid for both engines.
PRESETS = ("fast", "balanced", "smallest", "maximum")


class FpkgError(RuntimeError):
    pass


class EngineNotFound(FpkgError):
    pass


class DiskFullError(FpkgError):
    """The output drive ran out of space; the message is meant for the user."""


_DISK_FULL_WINERRORS = {39, 112}
_DISK_FULL_TEXT = (
    "not enough space", "no space left", "disk full", "disk is full",
    "espacio suficiente", "no queda espacio", "disco lleno",
)
_DISK_FULL_FREE_LIMIT = 512 * 1024 * 1024


# --------------------------------------------------------------------------
# Engine location
# --------------------------------------------------------------------------

def _config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_engine_path(path: str | os.PathLike[str]) -> None:
    data = _config()
    data["engine"] = str(Path(path).expanduser())
    try:
        CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass


def _candidate_paths() -> list[Path]:
    """Every place fpkg-cli(.exe) might be. Supports both layouts: the engine
    dropped at the app root (a fpkg-cli/ folder with sony-sdk/ as a sibling) and
    the engine inside an engine/ folder."""
    out: list[Path] = []
    env = os.environ.get("MODGAMES_FPKG_CLI")
    if env:
        out.append(Path(env).expanduser())
    saved = _config().get("engine")
    if saved:
        out.append(Path(saved).expanduser())
    # <base>/fpkg-cli(.exe), <base>/fpkg-cli/fpkg-cli(.exe),
    # <base>/engine/fpkg-cli(.exe), <base>/engine/fpkg-cli/fpkg-cli(.exe)
    for base in (APP_DIR, HERE):
        for sub in ("", "fpkg-cli", "engine", os.path.join("engine", "fpkg-cli")):
            out.append(base / sub if sub else base)
    found = shutil.which("fpkg-cli") or shutil.which("fpkg-cli.exe")
    if found:
        out.append(Path(found))
    return out


def _resolve_exe(cand: Path) -> Path | None:
    """From a candidate that may be the exe itself, a folder containing it, or a
    folder with a fpkg-cli/ subfolder, return the actual exe path if it exists."""
    try:
        if cand.is_file() and cand.name.lower().startswith("fpkg-cli"):
            return cand
        for name in EXE_NAMES:
            if (cand / name).is_file():
                return cand / name
            if (cand / "fpkg-cli" / name).is_file():
                return cand / "fpkg-cli" / name
    except OSError:
        return None
    return None


def find_engine() -> Path | None:
    for cand in _candidate_paths():
        p = _resolve_exe(cand)
        if p is not None:
            return p.resolve()
    return None


def engine_ready() -> bool:
    return find_engine() is not None


def _require_engine() -> Path:
    engine = find_engine()
    if engine is None:
        raise EngineNotFound(
            "No se encontró el motor fpkg (fpkg-cli). Colócalo junto a la app "
            "(carpeta «fpkg-cli» o «engine»), o selecciónalo con el botón del motor."
        )
    return engine


# --------------------------------------------------------------------------
# disk-full helpers
# --------------------------------------------------------------------------

def _human(n: float) -> str:
    n = float(max(0, n))
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if n < 1024 or unit == "TiB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.2f} {unit}"
        n /= 1024
    return f"{n:.2f} TiB"


def _free_bytes(path: Path) -> int | None:
    try:
        return shutil.disk_usage(path).free
    except OSError:
        return None


def _drive_name(path: Path) -> str:
    return path.anchor or str(path)


def _looks_like_disk_full_text(text: str) -> bool:
    low = text.lower()
    return any(m in low for m in _DISK_FULL_TEXT)


def _is_disk_full_exc(exc: BaseException) -> bool:
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, DiskFullError):
            return True
        if isinstance(exc, OSError) and (
            exc.errno == errno.ENOSPC or getattr(exc, "winerror", None) in _DISK_FULL_WINERRORS
        ):
            return True
        if _looks_like_disk_full_text(str(exc)):
            return True
        exc = exc.__cause__ or exc.__context__
    return False


def _disk_full_message(path: Path, needed: int | None = None) -> str:
    free = _free_bytes(path)
    text = f"La unidad {_drive_name(path)} se quedó sin espacio libre y el proceso se detuvo."
    if free is not None:
        text += f" Espacio libre ahora: {_human(free)}."
    if needed:
        text += f" Para este juego conviene tener libres al menos {_human(needed)} en esa unidad."
    text += " Libera espacio o elige otra unidad de salida y vuelve a intentarlo."
    return text


def _hidden_window_kwargs() -> dict:
    if os.name != "nt":
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000), "startupinfo": si}


def _elapsed(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _tree_bytes(root: Path) -> int:
    total = 0
    if root.is_file():
        try:
            return root.stat().st_size
        except OSError:
            return 0
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            try:
                total += (Path(dirpath) / f).stat().st_size
            except OSError:
                pass
    return total


# --------------------------------------------------------------------------
# subprocess runner with progress parsing + heartbeat + disk-full
# --------------------------------------------------------------------------

def _find_sony_sdk(engine: Path) -> Path | None:
    """Locate the Sony toolchain folder (sony-sdk/toolchain/prospero-pub-cmd.exe)
    near the engine, covering both layouts: sony-sdk next to fpkg-cli.exe, as a
    sibling of its folder (engine at the app root), or under an engine/ folder."""
    bases = [engine.parent, engine.parent.parent, APP_DIR, HERE,
             engine.parent.parent / "engine", APP_DIR / "engine"]
    seen: set[str] = set()
    for base in bases:
        try:
            cand = base / "sony-sdk"
            key = str(cand)
            if key in seen:
                continue
            seen.add(key)
            if (cand / "toolchain" / "prospero-pub-cmd.exe").is_file():
                return cand.resolve()
        except OSError:
            continue
    return None


def _engine_env(engine: Path) -> dict:
    """Point the Sony toolchain env var at the real sony-sdk folder if found, so
    the Sony SDK build engine works without the user configuring anything."""
    env = dict(os.environ)
    if "PSVIETHOA_SONY_SDK" not in env:
        sdk = _find_sony_sdk(engine)
        if sdk is not None:
            env["PSVIETHOA_SONY_SDK"] = str(sdk)
    return env


def _run(cmd, *, start, end, progress, log, label="", disk_path=None, needed=None,
         capture: list[str] | None = None, env: dict | None = None):
    if log:
        log("$ " + " ".join(_short(str(c)) for c in cmd))
    tail: deque[str] = deque(maxlen=80)
    started = time.monotonic()
    lock = threading.Lock()
    state = {"pct": start, "text": label, "last": started}
    stop = threading.Event()

    def heartbeat():
        while not stop.wait(1.0):
            with lock:
                idle = time.monotonic() - state["last"]
                pct, text = state["pct"], state["text"]
            if idle >= 2.0 and progress:
                progress(pct, f"{text} · en curso {_elapsed(time.monotonic() - started)}")

    proc = subprocess.Popen(
        [str(c) for c in cmd],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
        env=env,
        **_hidden_window_kwargs(),
    )
    beat = threading.Thread(target=heartbeat, daemon=True)
    beat.start()
    try:
        assert proc.stdout is not None
        for raw in proc.stdout:
            line = raw.rstrip("\r\n")
            if not line:
                continue
            tail.append(line)
            if capture is not None:
                capture.append(line)
            m = _PROGRESS.search(line)
            if m and progress:
                pct = max(0.0, min(100.0, float(m.group("pct"))))
                mapped = start + (end - start) * (pct / 100.0)
                phase = m.group("phase").strip()
                with lock:
                    state.update(pct=mapped, text=phase, last=time.monotonic())
                progress(mapped, phase)
            elif log:
                log(line)
        code = proc.wait()
    finally:
        stop.set()
        beat.join(timeout=2.0)

    if code != 0:
        if disk_path is not None:
            free = _free_bytes(disk_path)
            if any(_looks_like_disk_full_text(x) for x in tail) or (free is not None and free < _DISK_FULL_FREE_LIMIT):
                raise DiskFullError(_disk_full_message(disk_path, needed))
        reason = ""
        for line in reversed(tail):
            if not _PROGRESS.search(line) and line.strip():
                reason = line.strip()
                break
        raise FpkgError(f"El motor fpkg terminó con error (código {code}){': ' + reason if reason else ''}.")


def _short(s: str) -> str:
    return f'"{s}"' if " " in s else s


# --------------------------------------------------------------------------
# cover art
# --------------------------------------------------------------------------

# Preference order: the PS5 app icon first, then pics. Matched case-insensitively.
_COVER_NAMES = ("icon0.png", "icon0.dds", "pic1.png", "pic0.png", "pic1.dds")


def find_cover(source: str | os.PathLike[str]) -> Path | None:
    """Locate the game's cover art inside a source folder (sce_sys/icon0.png and
    friends). Returns None for image/.gp5 sources, where art is not loose on disk."""
    src = Path(source).expanduser()
    if not src.is_dir():
        return None
    # 1) the canonical location, checked case-insensitively
    for folder in (src / "sce_sys", src / "Sc0", src):
        try:
            if not folder.is_dir():
                continue
            lower = {p.name.lower(): p for p in folder.iterdir() if p.is_file()}
        except OSError:
            continue
        for name in _COVER_NAMES:
            if name in lower and name.endswith(".png"):
                return lower[name]
    # 2) shallow walk as a fallback (depth <= 2), preferring icon0.png
    best: Path | None = None
    try:
        base_depth = len(src.parts)
        for dirpath, dirs, files in os.walk(src):
            if len(Path(dirpath).parts) - base_depth > 2:
                dirs[:] = []
                continue
            names = {f.lower(): f for f in files}
            for name in _COVER_NAMES:
                if name in names and name.endswith(".png"):
                    cand = Path(dirpath) / names[name]
                    if name == "icon0.png":
                        return cand
                    best = best or cand
    except OSError:
        pass
    return best


# --------------------------------------------------------------------------
# public operations
# --------------------------------------------------------------------------

def inspect_source(source: str | os.PathLike[str], *, log: Log | None = None) -> dict:
    """Run `fpkg-cli inspect` and best-effort parse Content ID / version / title."""
    engine = _require_engine()
    src = Path(source).expanduser().resolve()
    lines: list[str] = []
    try:
        _run([engine, "--lang", "en", "inspect", str(src)],
             start=0.0, end=100.0, progress=None, log=None, capture=lines)
    except FpkgError as exc:
        if log:
            log(f"inspect: {exc}")
    text = "\n".join(lines)
    content_id = ""
    m = _CONTENT_ID.search(text)
    if m:
        content_id = m.group(1)
    # Title: prefer a quoted title ( ... title "Grand Theft Auto VI" ), never a
    # whole summary line (that produced garbage in the field before).
    title = ""
    tm = _TITLE.search(text)
    if tm:
        title = tm.group(1).strip()
    version = ""
    vm = _VERSION.search(text)
    if vm:
        version = vm.group(1)
    return {
        "content_id": content_id,
        "version": version,
        "title": title,
        "raw": text,
        "source_bytes": _tree_bytes(src),
    }


def build_fpkg(
    source: str | os.PathLike[str],
    output_dir: str | os.PathLike[str],
    *,
    content_id: str = "",
    title: str = "",
    version: str = "",
    kind: str = "app",            # app | homebrew | dlc
    engine_mode: str = "sony",    # sony | builtin
    image_mode: str = "plaintext",  # plaintext | native
    preset: str = "balanced",     # fast | balanced | smallest | maximum
    threads: int = 0,
    compute_sha256: bool = False,
    reference_pkg: str = "",      # base .pkg → build an update/patch
    patch_output: str = "update",  # update | full | both (only with reference_pkg)
    progress: Progress | None = None,
    log: Log | None = None,
    metrics: Metrics | None = None,
) -> dict:
    engine = _require_engine()
    src = Path(source).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not src.exists():
        raise FpkgError(f"El origen no existe: {src}")
    out.mkdir(parents=True, exist_ok=True)
    is_update = bool(reference_pkg.strip())
    if is_update:
        ref = Path(reference_pkg).expanduser().resolve()
        if not ref.is_file():
            raise FpkgError(f"No existe el PKG base para la actualización: {ref}")

    source_bytes = _tree_bytes(src)
    worst = int(source_bytes * 1.7) + 256 * 1024 * 1024
    free = _free_bytes(out)
    if log and free is not None and free < worst:
        log(f"Aviso: quedan {_human(free)} libres en {_drive_name(out)}; "
            f"el build puede necesitar hasta {_human(worst)}.")

    cmd = [engine, "--lang", "en", "build", "--source", str(src), "--output", str(out),
           "--kind", {"homebrew": "homebrew", "dlc": "dlc"}.get(kind, "app")]
    if content_id.strip():
        cmd += ["--content-id", content_id.strip()]
    if title.strip():
        cmd += ["--title", title.strip()]
    if version.strip():
        cmd += ["--version", version.strip()]
    if image_mode == "native":
        cmd += ["--image", "native"]
    if preset in PRESETS:
        # The preset maps to a different flag per engine, so send only the one that
        # applies (sending both makes the CLI warn that --preset has no effect under
        # the Sony SDK):
        #   Sony SDK  -> --sdk-compression-level (img_create --compression_level)
        #   built-in  -> --preset (Kraken level)
        uses_sony = is_update or engine_mode != "builtin"
        if uses_sony:
            # Fast=2, Balanced=4, Maximum=9; Smallest -> omit (img_create default 7).
            sdk_level = {"fast": "2", "balanced": "4", "maximum": "9"}.get(preset)
            if sdk_level is not None:
                cmd += ["--sdk-compression-level", sdk_level]
        else:
            cmd += ["--preset", preset]
    # Update / patch: needs the Sony SDK engine and a reference package.
    if is_update:
        cmd += ["--sdk-reference", str(ref),
                "--sdk-patch-output", patch_output if patch_output in ("update", "full", "both") else "update"]
    elif engine_mode == "builtin":
        cmd += ["--no-sony-sdk"]
    if threads and int(threads) > 0:
        cmd += ["--threads", str(int(threads))]
    if compute_sha256:
        cmd += ["--sha256"]

    before = _pkg_snapshot(out)
    start_t = time.monotonic()
    _run(cmd, start=0.0, end=100.0, progress=progress, log=log,
         label="Construyendo FPKG", disk_path=out, needed=worst, env=_engine_env(engine))

    pkg = _newest_new_pkg(out, before, start_t)
    final_bytes = pkg.stat().st_size if pkg and pkg.is_file() else None
    if metrics:
        metrics({"source_bytes": source_bytes, "final_bytes": final_bytes})
    if progress:
        progress(100.0, "Completado · FPKG generado")
    return {
        "ok": True,
        "operation": "fpkg-update" if is_update else "fpkg-build",
        "output_dir": str(out),
        "package": str(pkg) if pkg else "",
        "source_bytes": source_bytes,
        "final_bytes": final_bytes,
        "engine_mode": engine_mode,
        "is_update": is_update,
    }


def verify_package(path: str | os.PathLike[str], *, progress: Progress | None = None, log: Log | None = None) -> dict:
    engine = _require_engine()
    pkg = Path(path).expanduser().resolve()
    if not pkg.is_file():
        raise FpkgError(f"No existe el archivo: {pkg}")
    if progress:
        progress(0.0, "Verificando FPKG…")
    _run([engine, "--lang", "en", "verify", str(pkg)],
         start=0.0, end=100.0, progress=progress, log=log, label="Verificando FPKG…")
    if progress:
        progress(100.0, "FPKG verificado")
    return {"ok": True, "operation": "fpkg-verify", "package": str(pkg), "size": pkg.stat().st_size}


def _pkg_snapshot(folder: Path) -> dict:
    snap: dict[str, float] = {}
    try:
        for p in folder.glob("*.pkg"):
            try:
                snap[p.name] = p.stat().st_mtime
            except OSError:
                pass
    except OSError:
        pass
    return snap


def _newest_new_pkg(folder: Path, before: dict, start_t: float) -> Path | None:
    candidates: list[tuple[float, Path]] = []
    try:
        for p in folder.glob("*.pkg"):
            try:
                st = p.stat()
            except OSError:
                continue
            is_new = p.name not in before or st.st_mtime > before.get(p.name, 0) + 0.5
            if is_new:
                candidates.append((st.st_mtime, p))
    except OSError:
        return None
    if not candidates:
        # fall back to the newest .pkg overall
        try:
            allp = [(p.stat().st_mtime, p) for p in folder.glob("*.pkg")]
        except OSError:
            allp = []
        candidates = allp
    if not candidates:
        return None
    candidates.sort(key=lambda t: t[0])
    return candidates[-1][1]
