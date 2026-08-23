# CLAUDE.md — MotionType

Text-Animator-Plugin für DaVinci Resolve 20/21 (Free und Studio), Linux/Windows/macOS.
Aufbau: Fusion-Macro (`.setting`) plus Lua-Modifier-Fuses, gebündelt als `.drfx`.
Privates Projekt, kein Vertrieb. Vollständige Anforderungen in `ANFORDERUNGEN.md`.

## Goldene Regeln

1. **Nichts über die Fusion-API erfinden.** Sie ist schlecht dokumentiert. Wenn du dir bei
   einem Parameternamen, einer Fuse-Signatur oder dem Verhalten eines Modifiers nicht sicher
   bist: sag es und schlage einen Spike vor. Ein erfundener Parametername erzeugt keinen
   Fehler — Resolve lädt den Node einfach leer, und dann sucht der Mensch stundenlang.
2. **Parameternamen sind unveränderlich.** Sobald ein `InstanceInput` einmal in einem echten
   Projekt benutzt wurde, wird er nie umbenannt und nie gelöscht. Nur Anhängen. Ein
   umbenannter Input löscht kommentarlos die Einstellungen bestehender Timelines.
3. **Kein Handbetrieb.** `.setting`-Dateien im Installationsverzeichnis werden nie direkt
   editiert. Immer Quelle ändern → `build.py` → `install.py`.
4. **Immer `validate.py` nach jeder Änderung am Macro.** Läuft in Sekunden, fängt kaputte
   Referenzen und Syntaxfehler, bevor Resolve überhaupt startet.
5. **Nur Python-Standardbibliothek** in `tools/`. Kein pip, kein venv — muss auf allen drei
   Systemen ohne Setup laufen.
6. **Node-Namen im Macro immer mit `MT_` präfixen.** Sonst kollidieren sie mit Fusion-Standardnodes.

## Arbeitsablauf

Der Mensch hat Resolve, du nicht. Kein Feature gilt als fertig, bevor er es im Programm
gesehen hat. Deshalb:

```
Spike (Frage klären) → implementieren → build + validate →
Mensch testet in Resolve → Feedback → nachbessern
```

Halte Änderungen pro Runde klein genug, dass ein Testdurchlauf unter fünf Minuten dauert.
Bei einem Fehlerbericht aus Resolve immer zuerst nach dem Fusion-Konsolenoutput fragen
(Workspace → Console) — der zeigt Lua-Fehler, die im Inspector unsichtbar bleiben.

## Befehle

```bash
python3 tools/build.py            # Quellen → dist/MotionType.drfx
python3 tools/validate.py         # Syntax, Referenzen, Namensstabilität (N4)
python3 tools/install.py          # OS erkennen, an den richtigen Ort kopieren
python3 tools/smoketest.py        # Resolve-API: Testprojekt + Frame-Render
```

Nach `install.py` muss Resolve **neu gestartet** werden. Templates werden nur beim Start
eingelesen. Wenn eine Änderung nicht ankommt: das ist fast immer die Ursache.

## Konventionen

- `src/macro/controls.yaml` ist die Quelle der Wahrheit für alle Inspector-Controls.
  Nie das generierte `.setting` als Ausgangspunkt nehmen.
- Ein Style = eine JSON-Datei in `src/styles/`, validiert gegen `_schema.json`.
- Fuses kommentieren jeden nicht offensichtlichen API-Aufruf mit der Quelle, aus der das
  Verhalten bekannt ist (Manual-Seite, Forum-Thread, eigener Spike).
- Commits: `m1: `, `m2: `, ... nach Meilenstein, plus `spike: `, `build: `, `fix: `.

## Aktueller Stand

Meilenstein: **M0 (Spikes)**. S1 und S2 aus `ANFORDERUNGEN.md` §9 zuerst.
Vor M0-Abschluss wird nichts an der eigentlichen Engine gebaut.
