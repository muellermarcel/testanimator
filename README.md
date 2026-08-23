# MotionType

Text-Animator-Plugin fuer DaVinci Resolve 20/21 (Free und Studio) — Linux, Windows, macOS.
Privates Projekt. Arbeitsanweisung: [`CLAUDE.md`](CLAUDE.md). Vollstaendige Anforderungen:
[`ANFORDERUNGEN.md`](ANFORDERUNGEN.md).

**Meilenstein: M0 (Spikes).** Es gibt noch keine Animations-Engine — die haengt an
offenen Fragen zum Fusion-Follower-Modifier, siehe [`docs/spikes/`](docs/spikes/). Was
existiert, ist die Toolchain (Build/Validate/Install/Smoketest) und ein winziges
Platzhalter-Titel-Macro, das diese Toolchain einmal komplett durchspielt.

## Schnellstart

```bash
python3 tools/build.py       # src/ -> dist/MotionType.drfx
python3 tools/validate.py    # Syntax, Referenzen, Namensstabilitaet (N4)
python3 tools/install.py     # kopiert an den Resolve-Templates-/Fuses-Pfad des OS
# Resolve NEU STARTEN — Templates laden nur beim Start
python3 tools/smoketest.py   # nur mit laufendem Resolve: Testprojekt + Diagnose
```

`tools/install.py --dry-run` zeigt die Zielpfade, ohne etwas zu kopieren — nuetzlich auf
einer Maschine ohne installiertes Resolve.

## Naechste Schritte (fuer den Menschen, in Resolve)

1. `docs/spikes/S0-macro-format.md` — laedt das Platzhalter-Macro ueberhaupt fehlerfrei?
2. `docs/spikes/S1-follower-wort-zeile.md` und `S2-clip-laengen-unabhaengigkeit.md` — die
   beiden Spikes, die laut CLAUDE.md zuerst beantwortet werden muessen, bevor an der
   eigentlichen Engine (M1) gebaut wird.

Ergebnisse bitte als Rueckmeldung an Claude Code geben (siehe "Rueckmeldung, die ich
brauche" am Ende jeder Spike-Datei) — danach geht es mit M1 weiter.
