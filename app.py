from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import QObject, Property, QUrl, Signal, Slot
from PySide6.QtGui import QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication, QFileDialog

import fpkg_pipeline as fp

HERE = Path(__file__).resolve().parent
FROZEN = bool(getattr(sys, "frozen", False))
BASE = Path(getattr(sys, "_MEIPASS", HERE)) if FROZEN else HERE


def _human_size(value) -> str:
    if value is None:
        return "—"
    n = float(max(0, int(value)))
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    idx = 0
    while n >= 1024.0 and idx < len(units) - 1:
        n /= 1024.0
        idx += 1
    return f"{int(n)} {units[idx]}" if idx == 0 else f"{n:.2f} {units[idx]}"


class Bridge(QObject):
    changed = Signal()
    notice = Signal(str, str)
    _progress = Signal(float, str)
    _log_signal = Signal(str)
    _finished = Signal(bool, object, str)
    _metrics = Signal(object)
    _inspect_ready = Signal(object)

    def __init__(self):
        super().__init__()
        self.s = {
            "engineReady": False,
            "enginePath": "",
            "view": "build",          # build | update | verify
            "source": "",
            "cover": "",
            "output": "",
            "container": "",          # .pkg to verify
            "basePkg": "",            # base .pkg for update/patch
            "patchOutput": "update",  # update | full | both
            "contentId": "",
            "title": "",
            "version": "",
            "kind": "app",            # app | homebrew | dlc
            "engineMode": "sony",     # sony | builtin
            "imageMode": "plaintext",  # plaintext | native
            "preset": "balanced",     # fast | balanced | smallest | maximum
            "sha256": False,
            "busy": False,
            "progress": 0.0,
            "progressText": "0 %",
            "stage": "Listo para construir",
            "stageEn": "Ready to build",
            "elapsed": "0:00",
            "eta": "—",
            "log": "",
            "sourceSize": "—",
            "finalSize": "—",
            "game": "",
            "inspectStatus": "Selecciona la carpeta o imagen del juego.",
            "inspectStatusEn": "Select the game folder or image.",
            "inspecting": False,
        }
        self._lang = "es"
        self._t0 = 0.0
        self._eta_last_t = None
        self._eta_last_pct = None
        self._eta_rate = None
        self._eta_disp = None
        self._eta_tick_t = None
        self._progress.connect(self._on_progress)
        self._log_signal.connect(self._on_log)
        self._finished.connect(self._on_finished)
        self._metrics.connect(self._on_metrics)
        self._inspect_ready.connect(self._apply_inspect)
        self._refresh_engine()

    # ---- state plumbing ----
    @Property("QVariantMap", notify=changed)
    def state(self):
        return self.s

    def update(self, **values):
        self.s.update(values)
        self.changed.emit()

    @Slot(str, str)
    def setValue(self, key, value):
        self.update(**{key: value})

    @Slot(str, bool)
    def setFlag(self, key, value):
        self.update(**{key: bool(value)})

    @Slot(str)
    def setLang(self, lang):
        self._lang = "en" if str(lang) == "en" else "es"

    def _tr(self, es, en):
        return en if self._lang == "en" else es

    # ---- engine ----
    def _refresh_engine(self):
        engine = fp.find_engine()
        self.update(engineReady=engine is not None, enginePath=str(engine) if engine else "")

    @Slot()
    def browseEngine(self):
        start = self.s.get("enginePath") or str(Path.home())
        flt = "fpkg-cli (fpkg-cli.exe fpkg-cli);;Todos (*.*)" if sys.platform == "win32" else "Todos (*.*)"
        value, _ = QFileDialog.getOpenFileName(None, "Selecciona fpkg-cli", start, flt)
        if value:
            fp.save_engine_path(value)
            self._refresh_engine()
            if self.s["engineReady"]:
                self.notice.emit(self._tr("Motor fpkg listo", "fpkg engine ready"),
                                 self._tr("Se usará: ", "Will use: ") + self.s["enginePath"])

    # ---- source / inspect ----
    def _set_source(self, value: str):
        src = Path(value).expanduser().resolve()
        changed = str(src) != str(self.s.get("source") or "")
        cover_url = ""
        try:
            cover = fp.find_cover(src)
            if cover is not None:
                cover_url = QUrl.fromLocalFile(str(cover)).toString()
        except Exception:
            cover_url = ""
        patch = dict(source=str(src), cover=cover_url,
                     game=src.stem if src.is_file() else src.name,
                     inspecting=True, inspectStatus="Analizando el juego…",
                     inspectStatusEn="Analyzing the game…", sourceSize="—")
        # New game → drop the previous game's detected Content ID / title / version
        # so detection never carries over from the last source.
        if changed:
            patch.update(contentId="", title="", version="")
        self.update(**patch)
        if not self.s["engineReady"]:
            self.update(inspecting=False,
                        inspectStatus="Primero selecciona el motor fpkg (botón del motor).",
                        inspectStatusEn="Select the fpkg engine first (engine button).")
            return

        def worker():
            try:
                info = fp.inspect_source(src, log=lambda m: self._log_signal.emit(str(m)))
                self._inspect_ready.emit(info)
            except Exception as exc:
                self._inspect_ready.emit({"error": str(exc)})

        threading.Thread(target=worker, daemon=True, name="MODGAMES-FPKG-Inspect").start()

    @Slot(object)
    def _apply_inspect(self, info):
        data = dict(info or {})
        if data.get("error"):
            self.update(inspecting=False,
                        inspectStatus="No se pudo analizar: " + data["error"],
                        inspectStatusEn="Could not analyze: " + data["error"])
            return
        cid = data.get("content_id", "")
        ver = data.get("version", "")
        title = data.get("title", "")
        # Fields were cleared on game change, so set the freshly detected values
        # (this is what fixes the old game's Content ID sticking around).
        patch = {}
        if cid:
            patch["contentId"] = cid
        if title:
            patch["title"] = title
        if ver:
            patch["version"] = ver
        patch["sourceSize"] = _human_size(data.get("source_bytes"))
        label = cid or self.s.get("game", "")
        patch["inspecting"] = False
        patch["inspectStatus"] = ("Detectado · " + label) if label else "Analizado (sin param.json detectable)"
        patch["inspectStatusEn"] = ("Detected · " + label) if label else "Analyzed (no detectable param.json)"
        self.update(**patch)

    @Slot(str)
    def browse(self, key):
        start = self.s.get(key, "") or str(Path.home())
        if key == "sourceFolder":
            value = QFileDialog.getExistingDirectory(None, "Carpeta del juego (app)", start)
            if value:
                self._set_source(value)
            return
        if key == "sourceFile":
            value, _ = QFileDialog.getOpenFileName(
                None, "Imagen o proyecto del juego", start,
                "Imágenes / proyecto (*.exfat *.ffpfsc *.ffpfs *.ffpkg *.gp5);;Todos (*.*)")
            if value:
                self._set_source(value)
            return
        if key == "output":
            value = QFileDialog.getExistingDirectory(None, "Carpeta de salida del FPKG", start)
            if value:
                self.update(output=value)
            return
        if key == "container":
            value, _ = QFileDialog.getOpenFileName(None, "FPKG a verificar", start, "PKG (*.pkg);;Todos (*.*)")
            if value:
                self.update(container=value)
            return
        if key == "basePkg":
            value, _ = QFileDialog.getOpenFileName(None, "PKG base (juego original)", start, "PKG (*.pkg);;Todos (*.*)")
            if value:
                self.update(basePkg=value)

    @Slot()
    def rescan(self):
        if not self.s["busy"] and self.s.get("source"):
            self._set_source(self.s["source"])

    # ---- actions ----
    @Slot(str)
    def act(self, what):
        if self.s["busy"]:
            return
        if not self.s["engineReady"]:
            self.notice.emit(self._tr("Falta el motor", "Engine missing"),
                             self._tr("Selecciona el ejecutable fpkg-cli con el botón del motor.",
                                      "Select the fpkg-cli executable with the engine button."))
            return
        if what in ("build", "update") and (not self.s["source"] or not self.s["output"]):
            self.notice.emit(self._tr("Faltan datos", "Missing data"),
                             self._tr("Selecciona el origen del juego y la carpeta de salida.",
                                      "Select the game source and the output folder."))
            return
        if what == "update" and not self.s["basePkg"]:
            self.notice.emit(self._tr("Falta el PKG base", "Base PKG missing"),
                             self._tr("Selecciona el PKG original del juego para crear la actualización.",
                                      "Select the original game PKG to build the update."))
            return
        if what == "verify" and not self.s["container"]:
            self.notice.emit(self._tr("Faltan datos", "Missing data"),
                             self._tr("Selecciona un archivo .pkg para verificar.",
                                      "Select a .pkg file to verify."))
            return
        args = dict(self.s)
        self._t0 = time.monotonic()
        # ETA estimator state (reset each run)
        self._eta_last_t = None       # time of last real pct movement
        self._eta_last_pct = None     # pct at that movement
        self._eta_rate = None         # EMA of rate (pct per second)
        self._eta_disp = None         # smoothed displayed ETA (seconds)
        self._eta_tick_t = None       # time of last _on_progress call
        self.update(busy=True, progress=0.0, progressText="0 %",
                    stage="Iniciando…", stageEn="Starting…", elapsed="0:00", eta="—",
                    log="", finalSize="—")
        threading.Thread(target=self._worker, args=(what, args), daemon=True, name="MODGAMES-FPKG").start()

    def _worker(self, what, args):
        try:
            def progress(pct, stage):
                self._progress.emit(float(pct), str(stage))

            def log(msg):
                self._log_signal.emit(str(msg))

            if what in ("build", "update"):
                is_update = what == "update"
                result = fp.build_fpkg(
                    args["source"], args["output"],
                    content_id=args.get("contentId", ""),
                    title=args.get("title", ""),
                    version=args.get("version", ""),
                    kind=args.get("kind", "app"),
                    engine_mode=args.get("engineMode", "sony"),
                    image_mode=args.get("imageMode", "plaintext"),
                    preset=args.get("preset", "balanced"),
                    compute_sha256=bool(args.get("sha256", False)),
                    reference_pkg=args.get("basePkg", "") if is_update else "",
                    patch_output=args.get("patchOutput", "update"),
                    progress=progress, log=log,
                    metrics=lambda values: self._metrics.emit(dict(values)),
                )
            else:
                result = fp.verify_package(args["container"], progress=progress, log=log)
            self._finished.emit(True, result, "")
        except fp.DiskFullError as exc:
            self._finished.emit(False, {"disk_full": True}, str(exc))
        except Exception as exc:
            self._finished.emit(False, {}, str(exc))

    # ---- progress / log / finish ----
    @staticmethod
    def _fmt_time(seconds: float) -> str:
        s = int(max(0, seconds))
        h, rem = divmod(s, 3600)
        m, s = divmod(rem, 60)
        return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

    @Slot(float, str)
    def _on_progress(self, pct, stage):
        pct = max(0.0, min(100.0, pct))
        now = time.monotonic()
        elapsed = now - self._t0 if self._t0 else 0.0
        eta = self._estimate_eta(pct, now, elapsed)
        self.update(progress=pct / 100.0, progressText=f"{pct:.1f} %",
                    stage=stage, stageEn=stage, elapsed=self._fmt_time(elapsed), eta=eta)

    def _estimate_eta(self, pct, now, elapsed) -> str:
        """Smoothed ETA. The CLI reports progress in coarse, non-linear jumps, so
        a raw elapsed*(100-pct)/pct swings wildly. Instead we track the recent
        rate (EMA), count the ETA down smoothly between updates, and only show a
        number once there is enough signal — early guesses are the jumpiest."""
        tick_t = self._eta_tick_t if self._eta_tick_t is not None else now
        dt_tick = max(0.0, now - tick_t)
        self._eta_tick_t = now

        if self._eta_last_t is None:
            self._eta_last_t = now
            self._eta_last_pct = pct

        moved = self._eta_last_pct is not None and pct > self._eta_last_pct + 0.05
        if moved:
            dt = now - self._eta_last_t
            dpct = pct - self._eta_last_pct
            if dt > 0.05 and dpct > 0:
                inst = dpct / dt  # percent per second
                # EMA of the rate; trust history more than any single sample
                self._eta_rate = inst if self._eta_rate is None else (0.3 * inst + 0.7 * self._eta_rate)
            self._eta_last_t = now
            self._eta_last_pct = pct

        remaining = max(0.0, 100.0 - pct)
        target = None
        if self._eta_rate and self._eta_rate > 1e-6:
            target = remaining / self._eta_rate
        if pct >= 3.0 and elapsed > 3.0:
            cumulative = elapsed * remaining / pct
            target = cumulative if target is None else (0.6 * target + 0.4 * cumulative)
        if target is not None:
            target = max(0.0, min(target, 24 * 3600.0))

        if moved and target is not None:
            # ease toward the new estimate so re-anchoring never jumps hard
            self._eta_disp = target if self._eta_disp is None else self._eta_disp + 0.4 * (target - self._eta_disp)
        elif self._eta_disp is not None:
            # between updates: just count down in real time
            self._eta_disp = max(0.0, self._eta_disp - dt_tick)

        if pct >= 99.5:
            return "0:00"
        # Long stall guard: if the countdown bottomed out but progress has been
        # frozen for a while, we underestimated — show "calculating" not 0:00.
        stalled = self._eta_last_t is not None and (now - self._eta_last_t) > 15.0
        if self._eta_disp is not None and self._eta_disp <= 1.0 and stalled:
            return "…"
        ready = self._eta_disp is not None and pct >= 3.0 and elapsed > 4.0
        return self._fmt_time(self._eta_disp) if ready else "…"

    @Slot(str)
    def _on_log(self, msg):
        self.s["log"] = (self.s["log"] + msg + "\n")[-200000:]
        self.changed.emit()

    @Slot(object)
    def _on_metrics(self, values):
        data = dict(values or {})
        patch = {}
        if data.get("source_bytes") is not None:
            patch["sourceSize"] = _human_size(data.get("source_bytes"))
        if data.get("final_bytes") is not None:
            patch["finalSize"] = _human_size(data.get("final_bytes"))
        if patch:
            self.update(**patch)

    @Slot(bool, object, str)
    def _on_finished(self, ok, result, error):
        if ok:
            op = (result or {}).get("operation")
            if op in ("fpkg-build", "fpkg-update"):
                is_update = op == "fpkg-update"
                pkg = str(result.get("package") or "")
                final_text = _human_size(result.get("final_bytes"))
                self.update(busy=False, progress=1.0, progressText="100 %",
                            stage="Completado · " + ("actualización FPKG generada" if is_update else "FPKG generado"),
                            stageEn="Completed · " + ("FPKG update built" if is_update else "FPKG built"),
                            eta="0:00", finalSize=final_text)
                where = pkg if pkg else str(result.get("output_dir") or "")
                if is_update:
                    self.notice.emit(self._tr("Actualización generada", "Update built"),
                                     self._tr("Se generó el PKG de actualización:\n", "The update PKG was created:\n") + where)
                else:
                    self.notice.emit(self._tr("FPKG generado", "FPKG built"),
                                     self._tr("Se generó el FPKG:\n", "FPKG created:\n") + where)
            else:
                self.update(busy=False, progress=1.0, progressText="100 %",
                            stage="FPKG verificado", stageEn="FPKG verified", eta="0:00")
                self.notice.emit(self._tr("Verificación completa", "Verification complete"),
                                 self._tr("El FPKG es válido.", "The FPKG is valid."))
        else:
            self._on_log("ERROR: " + error)
            if (result or {}).get("disk_full"):
                self.update(busy=False, stage="Detenido · sin espacio en la unidad de salida",
                            stageEn="Stopped · out of space on the output drive")
                self.notice.emit(self._tr("Sin espacio en disco", "Out of disk space"), error)
            else:
                self.update(busy=False, stage="Falló", stageEn="Failed")
                self.notice.emit(self._tr("Proceso fallido", "Process failed"), error)


app = QApplication(sys.argv)
app.setApplicationName("MODGAMES FPKG Builder")
app.setWindowIcon(QIcon(str(BASE / "assets" / "modgames.ico")))
bridge = Bridge()
engine = QQmlApplicationEngine()
engine.rootContext().setContextProperty("bridge", bridge)
engine.load(QUrl.fromLocalFile(str(BASE / "qml" / "Main.qml")))
if not engine.rootObjects():
    raise SystemExit(2)
raise SystemExit(app.exec())
