# S3 — Lassen sich Fuses ins .drfx bündeln?

> ANFORDERUNGEN.md §9 S3: bestimmt, ob `install.py` einen oder zwei Wege braucht.
> §3.1 markiert die `Fuses/`-Ablage im .drfx bereits selbst mit "⚠ Ablage in M0
> verifizieren" — die Unsicherheit ist also schon im Anforderungsdokument bekannt.

## Aktueller Stand in diesem Repo

`tools/install.py` geht davon aus (Doku-Zitat aus §6: "Fuses liegen analog unter
`.../Fusion/Fuses/`"), dass ein `.drfx` einen `Fuses/`-Ordner enthalten darf, der beim
Installieren nach `<Fusion-Root>/Fuses/` entpackt wird. Das ist die Annahme mit der
**hoechsten** Konfidenz von allen dreien in dieser Datei, weil `.drfx` technisch nur ein ZIP
mit fester Ordnerstruktur ist (§6, letzter Satz) und Resolve beim Start typischerweise alle
`.drfx`-Inhalte anhand ihrer Top-Level-Ordnernamen an die passenden Unterordner unter
`Fusion/` verteilt — das ist die dokumentierte Funktionsweise von Resolves Template-
/Reactor-Paketen. Nicht sicher: ob das exakt genauso für lose, manuell kopierte Fuses gilt,
oder ob Fuses in einem `.drfx` grundsaetzlich ignoriert werden und immer separat nach
`Fusion/Fuses/` kopiert werden muessen (dann waere `install.py`s aktueller Weg — beides
tun — ohnehin schon richtig, nur der Bündelungs-Teil im .drfx waere fuer die Katz, aber
nicht schaedlich).

## Test (kurz, da M0 noch keine echten Fuses hat)

Sobald der erste echte Fuse existiert (voraussichtlich `MT_Stagger.fuse` in M1, nachdem S1
beantwortet ist):

1. `python3 tools/build.py && python3 tools/install.py`, Resolve neu starten.
2. In der Fusion-Page pruefen, ob der Fuse als Modifier im Rechtsklick-Menu auftaucht
   (Effects Library → Fuses, oder direkt beim Anwenden eines Modifiers auf einen Text+-Input).
3. Falls nicht: den `.fuse`-Inhalt des `.drfx` **zusaetzlich** manuell nach
   `~/.local/share/DaVinciResolve/Fusion/Fuses/` kopieren (ohne Neustart-Zyklus zu wiederholen
   — mit Neustart) und erneut pruefen. Wenn es dann funktioniert, war die Buendelung im
   `.drfx` nicht ausreichend, und `install.py` muss das ohnehin schon tut (kopiert
   `Fuses/*.fuse` direkt an den Zielort, unabhaengig vom `.drfx`-Mechanismus) — dann ist S3
   in dem Sinne beantwortet, dass die direkte Kopie der verlaessliche Weg ist.

## Rückmeldung, die ich brauche

Nur relevant, sobald der erste Fuse existiert (M1): taucht er nach Install+Neustart im
Fusion-UI auf, ja oder nein?
