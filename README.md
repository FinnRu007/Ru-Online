# Ru-Online

Kleines Windows-Programm, das den Rechner als **aktiv** hält, damit Microsoft
Teams (oder eine andere Anwendung mit Leerlauf-Erkennung) nicht von selbst auf
**„Abwesend“ / „Offline“** springt.

![Logo](icon.png)

## Wie es funktioniert

Windows misst über `GetLastInputInfo`, wie lange keine Taste gedrückt und die
Maus nicht bewegt wurde. Teams schaltet die Präsenz nach rund 5 Minuten
Leerlauf auf „Abwesend“.

Ru-Online sendet in einem festen Intervall (Standard: **alle 4 Minuten**) ein
einzelnes **F15**-Tastensignal. F15 ist eine Taste, die es im Tastatur-Protokoll
gibt, für die aber keine normale Tastatur eine physische Taste hat: sie erzeugt
kein Zeichen, wechselt keinen Fokus und stört keine laufende Anwendung – sie
setzt nur den Leerlauf-Zähler von Windows zurück. Damit bleibt die Präsenz auf
„Verfügbar“.

Zusätzlich kann Ru-Online **Energiesparmodus und Bildschirmschoner sperren**,
solange es läuft (`SetThreadExecutionState`), da Teams auch bei Ruhezustand oder
abgeschaltetem Display auf „Abwesend“ geht. Der Schalter ist standardmäßig an.

## Bedienung

1. `Ru-Online.exe` starten.
2. Intervall wählen (2 / 4 / 5 / 10 Minuten), Standard 4.
3. **Starten**. Die Statusanzeige wird grün, ein Countdown zählt bis zum
   nächsten Signal. Das Fenster kann minimiert werden.
4. **Stoppen** beendet das Signal und gibt die Energieeinstellungen wieder frei.
   Beim Schließen des Fensters passiert dasselbe automatisch.

### Grenzen

- Bei **gesperrtem Windows** (`Win`+`L`) hilft kein Eingabesignal – Teams zeigt
  dann „Abwesend“, bis du dich wieder anmeldest.
- Ein **manuell gesetzter** Teams-Status („Als abwesend anzeigen“ o. ä.) wird
  nicht überschrieben.
- Nur Windows.

## Lokal starten (ohne EXE)

```bash
pip install -r requirements.txt
python ru_online.py
```

## EXE selbst bauen (Windows)

Doppelklick auf `build_exe.bat`, oder manuell:

```bash
pip install -r requirements.txt
pyinstaller --noconfirm --onefile --windowed --name "Ru-Online" --icon "icon.ico" --add-data "icon.ico;." ru_online.py
```

Die fertige Datei liegt danach unter `dist\Ru-Online.exe`.

Bei jedem Push auf `main` baut außerdem ein GitHub-Actions-Workflow
(`.github/workflows/build.yml`) automatisch eine Windows-EXE und stellt sie
unter **Actions → Lauf → Artifacts** bereit.

## Projektstruktur

```
Ru-Online/
├── ru_online.py          Hauptprogramm (CustomTkinter-Oberfläche)
├── theme.py / widgets.py  Designsystem, 1:1 aus Ru-Design
├── make_icon.py           erzeugt icon.png / icon.ico (nur Pillow)
├── icon.ico / icon.png    App-Logo
├── requirements.txt
├── build_exe.bat          Windows-Build per Doppelklick
├── .github/workflows/build.yml
└── README.md
```

## Design

Nach dem gemeinsamen Regelwerk in
[FinnRu007/Ru-Design](https://github.com/FinnRu007/Ru-Design):
weißer Hintergrund, ein Akzent `#2A4CE0`, Pill-Buttons, Manrope/Inter
(Fallback Segoe UI).

## Lizenz

Frei nutzbar für private und interne Zwecke.
