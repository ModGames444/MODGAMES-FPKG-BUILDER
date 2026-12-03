<div align="center">

# 🎮 MODGAMES FPKG Builder

**Interfaz propia (PySide6/QML) para construir, actualizar y verificar FPKG de PS5**
_PS5 FPKG (FIH debug) · motor PSVIETHOA · Sony Publishing Tools 2.79 / LibProsperoPkg_

<!-- Reemplaza <usuario> por tu usuario/repo de GitHub -->
![Platform](https://img.shields.io/badge/Windows-x64-0078D6?logo=windows)
![UI](https://img.shields.io/badge/UI-PySide6%20%2F%20QML-41CD52?logo=qt)
![Lang](https://img.shields.io/badge/Idiomas-ES%20%2F%20EN-F59E0B)
![Engine](https://img.shields.io/badge/Motor-PSVIETHOA%20fpkg--cli-3B82F6)

</div>

---

## ¿Qué es?

**MODGAMES FPKG Builder** es una aplicación **independiente** con interfaz propia que empaqueta
juegos de PS5 en un FPKG (paquete debug/FIH). **No reimplementa la lógica de empaquetado**: pone una
interfaz limpia y ordenada por encima del motor del proyecto **PSVIETHOA FPKG Builder**, al que maneja
a través de su herramienta de línea de comandos (`fpkg-cli`). El empaquetado real lo siguen haciendo
las **Sony Publishing Tools 2.79** o el motor **LibProsperoPkg**, igual que la app original.

> ⚠️ Este es un proyecto independiente de la comunidad. **No está afiliado ni respaldado por PSVIETHOA**.
> Todo el crédito del motor y del empaquetado es de sus autores (ver [Créditos](#créditos)).

---

## ✨ Funciones

- **Construir FPKG** desde una carpeta de la app (o imagen `.exfat` / `.ffpfsc` / `.ffpkg` / proyecto `.gp5`).
- **Actualizar PKG (update)** — genera un parche contra un `.pkg` base instalado (`--sdk-reference`).
- **Verificar FPKG** ya creados.
- **Dos motores:** Sony SDK 2.79 (por defecto) o LibProsperoPkg.
- **4 niveles de compresión:** Rápido · Equilibrado · Más pequeño · Máximo
  (se traducen al motor activo: `--sdk-compression-level` en Sony, nivel Kraken en LibProsperoPkg).
- **Autodetección** de Content ID / Título / Versión desde el `param.json`, con carátula del juego.
- **Columna lateral** con secciones (Construir / Actualizar / Verificar), progreso con **tiempo estimado suavizado**, registro técnico y **detección de disco lleno**.
- **Bilingüe ES / EN** en vivo, tema oscuro/claro.
- Tipos de paquete: App · Homebrew · DLC. Imagen: Plaintext (FIH) / Native. SHA-256 opcional.

---

## 📋 Requisitos

- **Windows x64** (el motor usa herramientas de Sony de Windows).
- **Python 3.11+** solo si vas a ejecutar desde el código o compilar el `.exe` (el `.exe` final no lo necesita).
- El **motor fpkg** del repo PSVIETHOA, publicado una vez (ver abajo).

---

## 🚀 Instalación

### 1) Publica el motor `fpkg-cli` (una sola vez)
Necesitas el **SDK de .NET 10**. Desde el repo
[PSVIETHOA-FPKG-Builder](https://github.com/thanhsondev/PSVIETHOA-FPKG-Builder):

```powershell
dotnet publish src\PsViethoa.FpkgBuilder.Cli\PsViethoa.FpkgBuilder.Cli.csproj ^
  -c Release -r win-x64 --self-contained true ^
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true
```

### 2) Coloca el motor junto a la app
La app acepta dos disposiciones (usa la que prefieras):

```
MODGAMES_FPKG_BUILDER\
 ├─ fpkg-cli\fpkg-cli.exe                       (del publish anterior)
 ├─ sony-sdk\toolchain\prospero-pub-cmd.exe ... (carpeta libs\sony-sdk del repo)
 └─ redist\vc_redist.x64.exe                    (opcional; VC++ runtime)
```
…o dentro de una carpeta `engine\`. La app detecta `fpkg-cli.exe` sola y apunta el toolchain de Sony
(`PSVIETHOA_SONY_SDK`) automáticamente. También puedes indicar la ruta a mano con **«Seleccionar motor»**.

> Con el motor **LibProsperoPkg** no necesitas `sony-sdk\`. Con **Sony SDK**, si falla al arrancar, instala
> una vez `redist\vc_redist.x64.exe` (lo pide `prospero-pub-cmd.exe`).

### 3) Ejecuta
- **Desde el código:** `EJECUTAR_FUENTE.bat` (instala PySide6 si falta).
- **Compilar el .exe:** `COMPILAR_EXE.bat` → `dist\MODGAMES_FPKG_BUILDER.exe`
  (el motor `fpkg-cli\` y `sony-sdk\` quedan **junto** al .exe, no dentro).

---

## 🧩 Cómo funciona

```
Carpeta del juego / imagen / .gp5
            │
            ▼
   MODGAMES FPKG Builder (UI PySide6/QML)   ← esta app
            │  construye el comando + parsea progreso
            ▼
        fpkg-cli  (motor PSVIETHOA)
            │
            ▼
 Sony Publishing Tools 2.79  /  LibProsperoPkg
            │
            ▼
        juego.pkg  (FIH debug)
```

La app solo cubre el **FPKG de PS5** (construir / actualizar / verificar). Las demás funciones del
proyecto original (PS4, ZSTD, FTP, saves) **no** están incluidas aquí a propósito.

---

## 🙏 Créditos

Esta app es **solo una interfaz**. Todo el motor, el empaquetado y las herramientas son obra de:

- **PSVIETHOA — Nguyễn Thanh Sơn & Ngô Phi Phương** — [PSVIETHOA FPKG Builder](https://github.com/thanhsondev/PSVIETHOA-FPKG-Builder): la app multiplataforma, el pipeline de Sony SDK y el `fpkg-cli` que esta interfaz maneja.
- **Drakmor** — **LibProsperoPkg**, el motor de FPKG de PS5 (PFS, NAPS, Kraken, PlayGo, verificación) · [ampr_emu](https://github.com/drakmor/ampr_emu).
- **Maxton** — [LibOrbisPkg](https://github.com/maxton/LibOrbisPkg) (LGPL-3.0).
- **Sony** — Publishing Tools 2.79 (`prospero-pub-cmd`, `img_create`), toolkit `sdk-fpkg279`.
- **CyB1K** — PS4 Fake PKG Tools 3.87 (`orbis-pub-cmd`).
- **quer3q** — [ps5-dump-forge](https://github.com/quer3q/ps5-dump-forge) y [ampr-emu-ng](https://github.com/quer3q/ampr-emu-ng).
- **earthonion** — garlic-savemgr.
- [Wine](https://www.winehq.org/) · [Dokan](https://github.com/dokan-dev/dokany) · Fuentes JetBrains Mono & Inter (SIL OFL) · Material Design Icons (Apache 2.0).

**Interfaz MODGAMES FPKG Builder:** por **MODGAMES**.

---

## 📄 Licencia y responsabilidad

- La **interfaz** (código de esta app: `app.py`, `fpkg_pipeline.py`, `qml/`) es de **MODGAMES**.
  <!-- Elige e indica aquí tu licencia, p. ej. GPL-3.0 o MIT. -->
- El **motor `fpkg-cli` y las herramientas bajo `libs/`/`sony-sdk/` conservan sus licencias originales**
  (GPL-3.0-or-later, LGPL-3.0, etc.). Al distribuir esos binarios debes respetar sus términos.
- Estas herramientas son para **homebrew y desarrollo en tus propias consolas**. Úsalas de forma responsable.
  No se incluye ni se enlaza ningún contenido con copyright de terceros.

> Nota: algunos juegos que usan `sce::Ampr` pueden quedarse en la pantalla de carga al instalar el `.pkg`;
> en ese caso córrelos **como carpeta** (ShadowMount / itemzflow). Es una limitación del juego, no del empaquetado.

---

<div align="center">
Hecho por <b>MODGAMES</b> · sobre el motor de <b>PSVIETHOA</b>
</div>
