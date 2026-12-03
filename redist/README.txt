Dokan_x64.msi — Dokan Library 2.3.1.1000 (x64), unmodified installer from https://github.com/dokan-dev/dokany
(LGPL-3.0 / MIT — see license.lgpl.txt and license.mit.txt). SHA-256: 69ff8cb37bfec3a75921c85ffd1c6370b50a9ec4ecef2cf3a009d488dcbf5465
PSVIETHOA FPKG Builder installs it only when you click "Enable direct image mounting" (one admin prompt), so that
.exfat / .ffpfsc images can be mounted as a read-only virtual drive instead of being extracted to the temp folder.

vc_redist.x64.exe — Microsoft Visual C++ 2015-2022 Redistributable (x64), unmodified, from https://aka.ms/vs/17/release/vc_redist.x64.exe
(SHA-256: cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b). Needed by the bundled Sony Publishing Tools (sony-sdk\prospero-pub-cmd.exe); installed silently by
Setup.exe, or by the app on the first "Sony SDK" build when the libraries are missing.

vc_redist.x86.exe — Microsoft Visual C++ 2015-2022 Redistributable (x86), unmodified, from https://aka.ms/vs/17/release/vc_redist.x86.exe
(SHA-256: 0c09f2611660441084ce0df425c51c11e147e6447963c3690f97e0b25c55ed64).
vcredist_x86_2008.exe — Microsoft Visual C++ 2008 SP1 Redistributable (x86, MFC security update 9.0.30729.6161), unmodified
(SHA-256: 8742bcbf24ef328a72d2a27b693cc7071e38d3bb4b9b44dec42aa3d2c8d61d92).
Both are needed by the bundled PS4 Fake PKG Tools (orbis-pub\orbis-pub-cmd.exe, 32-bit); the app installs them on the first PS4
build when they are missing.
