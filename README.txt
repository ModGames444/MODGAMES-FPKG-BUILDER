==========================================================
  MODGAMES FPKG Builder
==========================================================

Qué es
------
Nuestra interfaz (estilo MODGAMES) para construir FPKG de PS5, manejando por
debajo el MOTOR fpkg del proyecto PSVIETHOA (su CLI «fpkg-cli»). No reimplementa
la lógica de fpkg: la conduce. El build real lo hacen las herramientas de Sony
(Publishing Tools 2.79) o el motor LibProsperoPkg, igual que la app original.

Flujo: carpeta de la app (o .exfat/.ffpfsc/.ffpkg/.gp5) -> fpkg-cli build -> .pkg

IMPORTANTE: los FPKG de PS5 son paquetes DEBUG (imagen FIH). Solo instalan en
consolas con el homebrew correspondiente. El origen solo se LEE, nunca se modifica.

-------------------------------------------------------------------
PASO 1 — Publicar el motor fpkg (se hace UNA sola vez)
-------------------------------------------------------------------
Necesitas el SDK de .NET 10 instalado. Desde la carpeta del repo
PSVIETHOA-FPKG-Builder-main, en PowerShell:

  dotnet publish src\PsViethoa.FpkgBuilder.Cli\PsViethoa.FpkgBuilder.Cli.csproj ^
    -c Release -r win-x64 --self-contained true ^
    -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true

El resultado queda en:
  src\PsViethoa.FpkgBuilder.Cli\bin\Release\net10.0\win-x64\publish\

Ahí estará «fpkg-cli.exe» (lleva embebidos LibProsperoPkg, LibOrbisPkg y
libScePubTools).

-------------------------------------------------------------------
PASO 2 — Colocar el motor junto a esta app
-------------------------------------------------------------------
Copia «fpkg-cli.exe» (y todo lo que haya en esa carpeta publish\) dentro de la
carpeta  engine\  de esta app:

  MODGAMES_FPKG_BUILDER\engine\fpkg-cli.exe

Para el motor SONY SDK (opción por defecto), copia además la carpeta
«libs\sony-sdk» del repo dentro de engine\, es decir:

  MODGAMES_FPKG_BUILDER\engine\sony-sdk\toolchain\prospero-pub-cmd.exe ...

La app detecta engine\fpkg-cli.exe sola y apunta el toolchain de Sony
(variable PSVIETHOA_SONY_SDK) a engine\sony-sdk automáticamente.
Si prefieres el motor LibProsperoPkg, NO necesitas sony-sdk; elige
«LibProsperoPkg» en la app.

Si no pones el motor en engine\, igual puedes seleccionarlo a mano con el botón
«Seleccionar motor» de la app (recuerda el toolchain de Sony para ese modo).

-------------------------------------------------------------------
PASO 3 — Usar la app
-------------------------------------------------------------------
Desde el código (para probar):
  1. Python 3.11+ (en Windows marca "Add to PATH").
  2. Doble clic en EJECUTAR_FUENTE.bat (instala PySide6 si falta).

Compilar el .exe de la interfaz (un solo archivo):
  1. Doble clic en COMPILAR_EXE.bat
  2. Queda en  dist\MODGAMES_FPKG_BUILDER.exe
  (El motor fpkg NO se mete dentro del .exe: va en la carpeta engine\ al lado,
   o se selecciona desde la app.)

En la app:
  - Pestaña «Construir FPKG»: elige el origen (Carpeta o Imagen/.gp5) y la
    carpeta de salida. Content ID, Título y Versión se autodetectan del
    param.json (déjalos vacíos salvo que quieras forzarlos).
  - Motor de build: Sony SDK 2.79 (por defecto) o LibProsperoPkg.
  - Tipo: App / Homebrew / DLC. Imagen: Plaintext (FIH, normal) o Native.
  - Barra de progreso con tiempo estimado, registro técnico y idioma ES/EN.
  - Pestaña «Verificar FPKG»: comprueba un .pkg ya creado.

-------------------------------------------------------------------
Notas
-------------------------------------------------------------------
- El motor fpkg es de Windows (herramientas de Sony). Esta interfaz está pensada
  para Windows x64.
- Toda la parte específica del motor (dónde está fpkg-cli y qué banderas usa cada
  opción) está aislada en fpkg_pipeline.py, por si hay que ajustar algo tras la
  primera prueba.
- Esta app cubre SOLO la construcción de FPKG de PS5. Las demás funciones del
  proyecto original (PS4, ZSTD, FTP, saves) no están incluidas aquí a propósito.
