import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: win
    visible: true
    width: Math.min(1280, Screen.desktopAvailableWidth - 80)
    height: Math.min(880, Screen.desktopAvailableHeight - 80)
    minimumWidth: Math.min(900, Screen.desktopAvailableWidth - 40)
    minimumHeight: Math.min(600, Screen.desktopAvailableHeight - 40)
    title: "MODGAMES FPKG Builder"

    property var s: bridge.state
    property bool dark: true
    property string lang: "es"
    onLangChanged: bridge.setLang(lang)

    readonly property var trEs: ({
        "subtitle": "PS5 FPKG (FIH debug) · motor PSVIETHOA · Sony Publishing Tools / LibProsperoPkg",
        "ready": "●  LISTO", "busy": "●  EN PROCESO",
        "engineOk": "Motor fpkg:", "engineMissing": "Falta el motor fpkg (fpkg-cli). Selecciónalo para poder construir.",
        "engineBtn": "Seleccionar motor",
        "navTitle": "SECCIONES",
        "navBuild": "Construir PKG", "navUpdate": "Actualizar PKG (update)", "navVerify": "Verificar PKG",
        "gamePlaceholder": "Selecciona un juego",
        "source": "Origen del juego", "sourceUpdate": "Carpeta de la actualización",
        "sourceFolder": "Carpeta", "sourceImage": "Imagen / .gp5",
        "sourcePh": "Carpeta de la app, .exfat, .ffpfsc, .ffpkg o .gp5",
        "output": "Carpeta de salida", "outputPh": "Dónde se guardará el .pkg",
        "basePkg": "PKG base (juego original)", "basePkgPh": "El .pkg del juego original a actualizar",
        "patchOutput": "Qué generar", "poUpdate": "Solo update", "poFull": "Solo completo", "poBoth": "Ambos",
        "contentId": "Content ID", "contentIdPh": "Se detecta solo; déjalo vacío para autodetectar",
        "title": "Título", "titlePh": "Opcional; se toma del param.json",
        "version": "Versión", "versionPh": "01.00",
        "engineLabel": "Motor de build", "engineSony": "Sony SDK 2.79", "engineBuiltin": "LibProsperoPkg",
        "kindLabel": "Tipo de paquete", "kindApp": "App", "kindHomebrew": "Homebrew", "kindDlc": "DLC",
        "imageLabel": "Imagen exterior", "imagePlain": "Plaintext (FIH)", "imageNative": "Native",
        "compressionLabel": "Compresión", "presetFast": "Rápido", "presetBalanced": "Equilibrado",
        "presetSmallest": "Más pequeño", "presetMaximum": "Máximo",
        "compressionHint": "Sony SDK: Rápido=2 · Equilibrado=4 · Más pequeño=7 · Máximo=9 (compression_level). LibProsperoPkg: ajusta el nivel Kraken.",
        "sha256": "Calcular SHA-256 del paquete",
        "fieldsNote": "Content ID, título y versión se autodetectan del param.json. Déjalos vacíos salvo que quieras forzarlos.",
        "build": "Construir FPKG", "buildUpdate": "Construir actualización",
        "updateNote": "La actualización usa el motor Sony SDK: compara la carpeta de la actualización con el PKG base y genera el update. El Content ID se toma del PKG base si lo dejas vacío.",
        "choose": "Elegir", "rescan": "Reanalizar",
        "stage": "Estado", "elapsed": "TRANSCURRIDO", "eta": "ESTIMADO RESTANTE",
        "mSource": "ORIGEN", "mFinal": "ARCHIVO .PKG",
        "log": "Registro técnico",
        "verifyFile": "Archivo .pkg a verificar", "verifyPh": "Selecciona un FPKG", "verifyBtn": "Verificar FPKG",
        "cid": "CONTENT ID", "ver": "VERSIÓN"
    })
    readonly property var trEn: ({
        "subtitle": "PS5 FPKG (FIH debug) · PSVIETHOA engine · Sony Publishing Tools / LibProsperoPkg",
        "ready": "●  READY", "busy": "●  WORKING",
        "engineOk": "fpkg engine:", "engineMissing": "The fpkg engine (fpkg-cli) is missing. Select it to build.",
        "engineBtn": "Select engine",
        "navTitle": "SECTIONS",
        "navBuild": "Build PKG", "navUpdate": "Update PKG", "navVerify": "Verify PKG",
        "gamePlaceholder": "Select a game",
        "source": "Game source", "sourceUpdate": "Update folder",
        "sourceFolder": "Folder", "sourceImage": "Image / .gp5",
        "sourcePh": "App folder, .exfat, .ffpfsc, .ffpkg or .gp5",
        "output": "Output folder", "outputPh": "Where the .pkg will be saved",
        "basePkg": "Base PKG (original game)", "basePkgPh": "The original game's .pkg to update",
        "patchOutput": "What to build", "poUpdate": "Update only", "poFull": "Full only", "poBoth": "Both",
        "contentId": "Content ID", "contentIdPh": "Auto-detected; leave empty to autodetect",
        "title": "Title", "titlePh": "Optional; taken from param.json",
        "version": "Version", "versionPh": "01.00",
        "engineLabel": "Build engine", "engineSony": "Sony SDK 2.79", "engineBuiltin": "LibProsperoPkg",
        "kindLabel": "Package kind", "kindApp": "App", "kindHomebrew": "Homebrew", "kindDlc": "DLC",
        "imageLabel": "Outer image", "imagePlain": "Plaintext (FIH)", "imageNative": "Native",
        "compressionLabel": "Compression", "presetFast": "Fast", "presetBalanced": "Balanced",
        "presetSmallest": "Smallest", "presetMaximum": "Maximum",
        "compressionHint": "Sony SDK: Fast=2 · Balanced=4 · Smallest=7 · Maximum=9 (compression_level). LibProsperoPkg: sets the Kraken level.",
        "sha256": "Compute package SHA-256",
        "fieldsNote": "Content ID, title and version are auto-detected from param.json. Leave empty unless you want to override.",
        "build": "Build FPKG", "buildUpdate": "Build update",
        "updateNote": "The update uses the Sony SDK engine: it compares the update folder against the base PKG and builds the update. Content ID is taken from the base PKG if left empty.",
        "choose": "Browse", "rescan": "Rescan",
        "stage": "Status", "elapsed": "ELAPSED", "eta": "EST. REMAINING",
        "mSource": "SOURCE", "mFinal": ".PKG FILE",
        "log": "Technical log",
        "verifyFile": ".pkg file to verify", "verifyPh": "Select an FPKG", "verifyBtn": "Verify FPKG",
        "cid": "CONTENT ID", "ver": "VERSION"
    })
    function t(k) { return (lang === "en" ? trEn[k] : trEs[k]) || k }

    property color bg: dark ? "#090f1c" : "#edf2f9"
    property color panel: dark ? "#111c2e" : "#ffffff"
    property color raised: dark ? "#19273d" : "#e7eef8"
    property color ink: dark ? "#edf4ff" : "#15243c"
    property color muted: dark ? "#94a8c5" : "#576b87"
    property color line: dark ? "#273952" : "#d3deed"
    property color accent: "#448dff"
    property color good: dark ? "#67dcb4" : "#197450"
    property color warn: dark ? "#f0c264" : "#a36b12"
    property color bad: dark ? "#ff8a8a" : "#c23b3b"

    property string view: s.view || "build"
    color: bg

    Connections {
        target: bridge
        function onNotice(title, body) { noticeDialog.title = title; noticeText.text = body; noticeDialog.open() }
    }

    Dialog {
        id: noticeDialog
        anchors.centerIn: parent
        modal: true
        width: Math.min(600, win.width - 80)
        standardButtons: Dialog.Ok
        Label { id: noticeText; width: parent.width; wrapMode: Text.WordWrap; color: ink }
    }

    component Field: ColumnLayout {
        property string label: ""
        property alias text: inp.text
        property string placeholder: ""
        property string valueKey: ""
        property string browseKey: ""
        spacing: 6
        Label { text: label; color: muted; font.pixelSize: 12; font.bold: true }
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Rectangle {
                Layout.fillWidth: true
                height: 40; radius: 9
                color: dark ? "#0c1525" : "#f7f9fc"; border.color: line
                TextInput {
                    id: inp
                    anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12
                    verticalAlignment: TextInput.AlignVCenter; clip: true
                    color: ink; selectByMouse: true; enabled: !s.busy
                    onEditingFinished: if (valueKey.length) bridge.setValue(valueKey, text)
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: placeholder; color: muted; visible: inp.text.length === 0
                    }
                }
            }
            Button {
                visible: browseKey.length > 0
                text: t("choose"); enabled: !s.busy
                onClicked: bridge.browse(browseKey)
                background: Rectangle { radius: 9; color: parent.hovered ? line : raised; border.color: line }
                contentItem: Text { text: parent.text; color: ink; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
            }
        }
    }

    component Seg: ColumnLayout {
        property string label: ""
        property string valueKey: ""
        property var options: []
        spacing: 6
        Layout.fillWidth: true
        Label { text: label; color: muted; font.pixelSize: 12; font.bold: true }
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Repeater {
                model: options
                delegate: Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 40; radius: 10
                    property bool sel: (s[valueKey] || "") === modelData.code
                    color: sel ? accent : raised
                    border.color: sel ? accent : line
                    Text { anchors.centerIn: parent; text: modelData.label; color: sel ? "white" : ink; font.pixelSize: 12; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !s.busy; onClicked: bridge.setValue(valueKey, modelData.code) }
                }
            }
        }
    }

    component Metric: Rectangle {
        property string label: ""
        property string value: "—"
        property color valueColor: ink
        Layout.fillWidth: true
        Layout.minimumWidth: 150
        height: 74; radius: 11
        color: dark ? "#0c1525" : "#f7f9fc"; border.color: line
        ColumnLayout {
            anchors.fill: parent; anchors.margins: 12; spacing: 4
            Label { text: label; color: muted; font.pixelSize: 11; font.bold: true }
            Label { text: value; color: valueColor; font.pixelSize: 19; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
        }
    }

    component Card: Rectangle {
        default property alias content: inner.data
        property int pad: 18
        Layout.fillWidth: true
        radius: 14; color: panel; border.color: line
        implicitHeight: inner.implicitHeight + pad * 2
        ColumnLayout { id: inner; anchors.fill: parent; anchors.margins: pad; spacing: 14 }
    }

    component SourceRow: ColumnLayout {
        property string label: ""
        Layout.fillWidth: true; spacing: 6
        Label { text: label; color: muted; font.pixelSize: 12; font.bold: true }
        RowLayout {
            Layout.fillWidth: true; spacing: 8
            Rectangle {
                Layout.fillWidth: true; height: 40; radius: 9
                color: dark ? "#0c1525" : "#f7f9fc"; border.color: line
                TextInput {
                    id: srcInput
                    anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12
                    verticalAlignment: TextInput.AlignVCenter; clip: true
                    color: ink; selectByMouse: true; enabled: !s.busy
                    text: s.source
                    onEditingFinished: bridge.setValue("source", text)
                    Text { anchors.verticalCenter: parent.verticalCenter; text: t("sourcePh"); color: muted; visible: srcInput.text.length === 0 }
                }
            }
            Button {
                text: t("sourceFolder"); enabled: !s.busy
                onClicked: bridge.browse("sourceFolder")
                background: Rectangle { radius: 9; color: parent.hovered ? line : raised; border.color: line }
                contentItem: Text { text: parent.text; color: ink; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
            }
            Button {
                text: t("sourceImage"); enabled: !s.busy
                onClicked: bridge.browse("sourceFile")
                background: Rectangle { radius: 9; color: parent.hovered ? line : raised; border.color: line }
                contentItem: Text { text: parent.text; color: ink; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
            }
        }
    }

    component PrimaryButton: Button {
        Layout.fillWidth: true; Layout.preferredHeight: 48
        enabled: !s.busy && s.engineReady
        background: Rectangle { radius: 11; color: parent.down ? "#2464c5" : (parent.hovered ? "#609fff" : accent); opacity: parent.enabled ? 1 : 0.5 }
        contentItem: Text { text: parent.text; color: "#ffffff"; font.pixelSize: 15; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        // Header
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 86
            color: panel
            RowLayout {
                anchors.fill: parent; anchors.leftMargin: 24; anchors.rightMargin: 24; spacing: 16
                Image { source: Qt.resolvedUrl("../assets/modgames.png"); Layout.preferredWidth: 44; Layout.preferredHeight: 44; fillMode: Image.PreserveAspectFit; asynchronous: true }
                ColumnLayout {
                    spacing: 2
                    Label { text: "MODGAMES FPKG Builder"; color: ink; font.pixelSize: 21; font.bold: true }
                    Label { text: t("subtitle"); color: muted; font.pixelSize: 11 }
                }
                Item { Layout.fillWidth: true }
                Rectangle {
                    radius: 8; implicitWidth: statusRow.implicitWidth + 24; implicitHeight: 30
                    color: s.busy ? (dark ? "#3a2d16" : "#fff1cf") : (dark ? "#112e2e" : "#ddf5eb")
                    RowLayout { id: statusRow; anchors.centerIn: parent
                        Label { text: s.busy ? t("busy") : t("ready"); color: s.busy ? warn : good; font.pixelSize: 12; font.bold: true } }
                }
                Row {
                    spacing: 0
                    Repeater {
                        model: [{code: "es", label: "ES"}, {code: "en", label: "EN"}]
                        delegate: Rectangle {
                            width: 40; height: 30
                            color: win.lang === modelData.code ? accent : raised; border.color: line
                            Text { anchors.centerIn: parent; text: modelData.label; color: win.lang === modelData.code ? "#ffffff" : ink; font.pixelSize: 12; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: win.lang = modelData.code }
                        }
                    }
                }
                Switch { checked: dark; onToggled: dark = checked; text: "🌙" }
            }
        }

        // Body: sidebar + content
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            // Sidebar
            Rectangle {
                Layout.preferredWidth: 232
                Layout.fillHeight: true
                color: dark ? "#0c1525" : "#f2f6fc"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 16
                    spacing: 8
                    Label { text: t("navTitle"); color: muted; font.pixelSize: 11; font.bold: true; Layout.bottomMargin: 4 }
                    Repeater {
                        model: [{ code: "build", label: t("navBuild") },
                                { code: "update", label: t("navUpdate") },
                                { code: "verify", label: t("navVerify") }]
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            implicitHeight: 44; radius: 10
                            property bool sel: win.view === modelData.code
                            color: sel ? accent : (navMouse.containsMouse ? raised : "transparent")
                            border.color: sel ? accent : "transparent"
                            RowLayout {
                                anchors.fill: parent; anchors.leftMargin: 14; anchors.rightMargin: 10; spacing: 8
                                Rectangle { width: 8; height: 8; radius: 4; color: sel ? "white" : muted }
                                Label { text: modelData.label; color: sel ? "white" : ink; font.pixelSize: 13; font.bold: sel; Layout.fillWidth: true; elide: Text.ElideRight }
                            }
                            MouseArea {
                                id: navMouse
                                anchors.fill: parent; hoverEnabled: true
                                enabled: !s.busy
                                onClicked: bridge.setValue("view", modelData.code)
                            }
                        }
                    }
                    Item { Layout.fillHeight: true }
                }
            }

            // Content
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentWidth: availableWidth
                clip: true

                ColumnLayout {
                    width: win.width - 232
                    spacing: 16

                    // Engine banner
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.topMargin: 18; Layout.leftMargin: 22; Layout.rightMargin: 22
                        radius: 12
                        color: s.engineReady ? (dark ? "#112a22" : "#e3f6ec") : (dark ? "#3a1b1b" : "#fbe3e3")
                        border.color: s.engineReady ? good : bad
                        implicitHeight: engineRow.implicitHeight + 24
                        RowLayout {
                            id: engineRow
                            anchors.fill: parent; anchors.margins: 14; spacing: 12
                            Label {
                                Layout.fillWidth: true; wrapMode: Text.WordWrap
                                color: s.engineReady ? good : bad; font.pixelSize: 12; font.bold: true
                                text: s.engineReady ? (t("engineOk") + " " + s.enginePath) : t("engineMissing")
                            }
                            Button {
                                text: t("engineBtn"); enabled: !s.busy
                                onClicked: bridge.browseEngine()
                                background: Rectangle { radius: 9; color: parent.hovered ? line : raised; border.color: line }
                                contentItem: Text { text: parent.text; color: ink; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            }
                        }
                    }

                    // ===== BUILD VIEW =====
                    ColumnLayout {
                        visible: win.view === "build"
                        Layout.fillWidth: true
                        Layout.leftMargin: 22; Layout.rightMargin: 22
                        spacing: 16

                        Card {
                            RowLayout {
                                Layout.fillWidth: true; spacing: 16
                                Rectangle {
                                    Layout.preferredWidth: 92; Layout.preferredHeight: 92; radius: 10
                                    color: raised; border.color: line; clip: true
                                    Image {
                                        anchors.fill: parent; source: s.cover || ""
                                        fillMode: Image.PreserveAspectCrop
                                        visible: (s.cover && s.cover.length > 0) && status === Image.Ready
                                        asynchronous: true; cache: false
                                    }
                                    Text { anchors.centerIn: parent; visible: !(s.cover && s.cover.length > 0); text: "FPKG"; color: muted; font.pixelSize: 18; font.bold: true }
                                }
                                ColumnLayout {
                                    Layout.fillWidth: true; spacing: 8
                                    Label { text: (s.game && s.game.length > 0) ? s.game : t("gamePlaceholder"); color: ink; font.pixelSize: 20; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
                                    Label { text: (lang === "en" ? s.inspectStatusEn : s.inspectStatus) || ""; color: muted; font.pixelSize: 12; elide: Text.ElideRight; Layout.fillWidth: true }
                                    RowLayout {
                                        spacing: 22
                                        ColumnLayout { spacing: 2
                                            Label { text: t("cid"); color: muted; font.pixelSize: 10; font.bold: true }
                                            Label { text: s.contentId || "—"; color: ink; font.pixelSize: 13; font.bold: true } }
                                        ColumnLayout { spacing: 2
                                            Label { text: t("ver"); color: muted; font.pixelSize: 10; font.bold: true }
                                            Label { text: s.version || "—"; color: ink; font.pixelSize: 13; font.bold: true } }
                                    }
                                }
                                Button {
                                    text: t("rescan"); enabled: !s.busy && s.source && s.source.length > 0
                                    onClicked: bridge.rescan()
                                    background: Rectangle { radius: 9; color: parent.hovered ? line : raised; border.color: line }
                                    contentItem: Text { text: parent.text; color: ink; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                            }
                        }

                        Card {
                            SourceRow { label: t("source") }
                            Field { Layout.fillWidth: true; label: t("output"); placeholder: t("outputPh"); valueKey: "output"; browseKey: "output"; text: s.output }

                            Seg { label: t("engineLabel"); valueKey: "engineMode"
                                options: [{ code: "sony", label: t("engineSony") }, { code: "builtin", label: t("engineBuiltin") }] }
                            Seg { label: t("kindLabel"); valueKey: "kind"
                                options: [{ code: "app", label: t("kindApp") }, { code: "homebrew", label: t("kindHomebrew") }, { code: "dlc", label: t("kindDlc") }] }
                            Seg { label: t("imageLabel"); valueKey: "imageMode"
                                options: [{ code: "plaintext", label: t("imagePlain") }, { code: "native", label: t("imageNative") }] }
                            Seg { label: t("compressionLabel"); valueKey: "preset"
                                options: [{ code: "fast", label: t("presetFast") }, { code: "balanced", label: t("presetBalanced") },
                                          { code: "smallest", label: t("presetSmallest") }, { code: "maximum", label: t("presetMaximum") }] }
                            Label { text: t("compressionHint"); color: muted; font.pixelSize: 11; wrapMode: Text.WordWrap; Layout.fillWidth: true }

                            Field { Layout.fillWidth: true; label: t("contentId"); placeholder: t("contentIdPh"); valueKey: "contentId"; text: s.contentId }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 14
                                Field { Layout.fillWidth: true; label: t("title"); placeholder: t("titlePh"); valueKey: "title"; text: s.title }
                                ColumnLayout { Layout.preferredWidth: 160
                                    Field { Layout.fillWidth: true; label: t("version"); placeholder: t("versionPh"); valueKey: "version"; text: s.version } }
                            }
                            Label { text: t("fieldsNote"); color: muted; font.pixelSize: 12; wrapMode: Text.WordWrap; Layout.fillWidth: true }

                            RowLayout {
                                spacing: 10
                                CheckBox { checked: s.sha256; enabled: !s.busy; onToggled: bridge.setFlag("sha256", checked) }
                                Label { text: t("sha256"); color: ink; font.pixelSize: 13; verticalAlignment: Text.AlignVCenter }
                            }
                            PrimaryButton { text: t("build"); onClicked: bridge.act("build") }
                        }
                    }

                    // ===== UPDATE VIEW =====
                    ColumnLayout {
                        visible: win.view === "update"
                        Layout.fillWidth: true
                        Layout.leftMargin: 22; Layout.rightMargin: 22
                        spacing: 16
                        Card {
                            Label { text: t("updateNote"); color: muted; font.pixelSize: 12; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                            SourceRow { label: t("sourceUpdate") }
                            Field { Layout.fillWidth: true; label: t("basePkg"); placeholder: t("basePkgPh"); valueKey: "basePkg"; browseKey: "basePkg"; text: s.basePkg }
                            Field { Layout.fillWidth: true; label: t("output"); placeholder: t("outputPh"); valueKey: "output"; browseKey: "output"; text: s.output }
                            Seg { label: t("patchOutput"); valueKey: "patchOutput"
                                options: [{ code: "update", label: t("poUpdate") }, { code: "full", label: t("poFull") }, { code: "both", label: t("poBoth") }] }
                            Seg { label: t("compressionLabel"); valueKey: "preset"
                                options: [{ code: "fast", label: t("presetFast") }, { code: "balanced", label: t("presetBalanced") },
                                          { code: "smallest", label: t("presetSmallest") }, { code: "maximum", label: t("presetMaximum") }] }
                            Field { Layout.fillWidth: true; label: t("contentId"); placeholder: t("contentIdPh"); valueKey: "contentId"; text: s.contentId }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 14
                                Field { Layout.fillWidth: true; label: t("title"); placeholder: t("titlePh"); valueKey: "title"; text: s.title }
                                ColumnLayout { Layout.preferredWidth: 160
                                    Field { Layout.fillWidth: true; label: t("version"); placeholder: t("versionPh"); valueKey: "version"; text: s.version } }
                            }
                            PrimaryButton { text: t("buildUpdate"); onClicked: bridge.act("update") }
                        }
                    }

                    // ===== VERIFY VIEW =====
                    ColumnLayout {
                        visible: win.view === "verify"
                        Layout.fillWidth: true
                        Layout.leftMargin: 22; Layout.rightMargin: 22
                        spacing: 16
                        Card {
                            Field { Layout.fillWidth: true; label: t("verifyFile"); placeholder: t("verifyPh"); valueKey: "container"; browseKey: "container"; text: s.container }
                            PrimaryButton { text: t("verifyBtn"); onClicked: bridge.act("verify") }
                        }
                    }

                    // ===== PROGRESS (shared) =====
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.leftMargin: 22; Layout.rightMargin: 22
                        radius: 14; color: panel; border.color: line
                        implicitHeight: prog.implicitHeight + 36
                        ColumnLayout {
                            id: prog
                            anchors.fill: parent; anchors.margins: 18; spacing: 14
                            RowLayout {
                                Layout.fillWidth: true
                                Label { text: t("stage"); color: muted; font.pixelSize: 12; font.bold: true }
                                Item { Layout.fillWidth: true }
                                Label { text: s.progressText; color: accent; font.pixelSize: 16; font.bold: true }
                            }
                            Label { text: (lang === "en" ? s.stageEn : s.stage) || ""; color: ink; font.pixelSize: 14; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                            Rectangle {
                                Layout.fillWidth: true; height: 20; radius: 10; color: raised; border.color: line
                                Rectangle {
                                    height: parent.height; width: Math.max(0, Math.min(1, s.progress)) * parent.width; radius: 10
                                    gradient: Gradient { orientation: Gradient.Horizontal
                                        GradientStop { position: 0.0; color: "#2f7bf0" }
                                        GradientStop { position: 1.0; color: "#5fd0ff" } }
                                    Behavior on width { NumberAnimation { duration: 180 } }
                                }
                            }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 14
                                Metric { label: t("elapsed"); value: s.elapsed }
                                Metric { label: t("eta"); value: s.eta }
                                Metric { label: t("mSource"); value: s.sourceSize }
                                Metric { label: t("mFinal"); value: s.finalSize; valueColor: accent }
                            }
                        }
                    }

                    // ===== LOG (shared) =====
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.leftMargin: 22; Layout.rightMargin: 22; Layout.bottomMargin: 22
                        radius: 14; color: panel; border.color: line
                        implicitHeight: 230
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 16; spacing: 8
                            Label { text: t("log"); color: muted; font.pixelSize: 12; font.bold: true }
                            ScrollView {
                                Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                                TextArea {
                                    readOnly: true; text: s.log; color: ink
                                    font.family: "Consolas, monospace"; font.pixelSize: 11
                                    wrapMode: TextArea.NoWrap
                                    background: Rectangle { color: dark ? "#0a1120" : "#f4f7fb"; radius: 8; border.color: line }
                                    onTextChanged: cursorPosition = length
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
