# S0 — Ist das generierte Macro-Format ueberhaupt korrekt?

Kein Spike aus ANFORDERUNGEN §9, sondern eine Vorbedingung dafuer: `tools/build.py`
erzeugt ein `.setting` nach einem Format (`GroupOperator` mit `InstanceInput`/
`UserControls`/`ordered()`-Tabellen), das ich aus vielen oeffentlich einsehbaren
Fusion-Macro-Exporten kenne, aber **nicht selbst getestet habe** — ich habe kein Resolve.
Bevor S1/S2 sinnvoll angegangen werden, muss klar sein, dass Resolve diese Datei ueberhaupt
laedt.

## Konfidenz

- Grundstruktur (`Tools = ordered() { Name = GroupOperator { ... } }`,
  `InstanceInput { SourceOp = ..., Source = ... }`): mittel-hoch — das ist die Form, die
  Fusions eigener "Export Macro..."-Befehl erzeugt und die in etlichen Community-Macros so
  aussieht.
- `UserControls`-Block mit `LINKID_DataType` / `LINKS_Name` / `INPID_InputControl` /
  `ICS_ControlPage` fuer Label und Tab-Zuordnung im Edit-Inspector: **niedrig-mittel**. Das
  ist der Teil, der am ehesten falsch ist. Wenn er falsch ist, laedt Resolve den Node
  trotzdem — nur ohne huebsche Labels/Tabs, mit den rohen Input-Namen stattdessen.

## Test (5 Minuten)

1. `python3 tools/build.py && python3 tools/install.py`
2. Resolve **neu starten** (Templates laden nur beim Start).
3. Edit-Page → Effects Library → Titles. Erscheint "MotionType"?
4. Titel auf eine Timeline ziehen, Inspector oeffnen.
   - Erscheinen die drei Felder (Text, Font, Size)? Mit lesbaren Labels?
   - Gibt es einen Tab "Text" oder liegen die Felder ungruppiert da?
5. Falls der Titel **nicht** in der Library erscheint oder der Node leer/kaputt aussieht:
   Workspace → Console (Fusion-Konsole) oeffnen, dort stehen Lua-Fehler, die der Inspector
   nicht zeigt.

## Rueckmeldung, die ich brauche

- Screenshot oder Text der Konsole, falls ein Fehler auftaucht.
- Falls es laedt, aber ohne Labels/Tabs: das reicht mir, um den `UserControls`-Teil in
  `build.py` gezielt zu korrigieren, statt weiter zu raten.

## Ergebnis (Testrunden 1-2, Resolve 21 Studio, Fedora)

Grundstruktur **bestaetigt**: Titel erscheint in der Library, laedt sich auf die Timeline,
Inspector zeigt Text/Font/Size mit lesbaren Labels im Tab "Text". `INPID_InputControl`
braucht das Suffix `Control` (`SliderControl`, nicht `Slider`) — sonst rendert Resolve das
Feld kommentarlos gar nicht. `FontControl` als Widget-Name fuer MT_Font war ein bestaetigter
Fehlschlag (Feld danach unbedienbar), zurueckgesetzt auf `TextEditControl`.

Offen: Der gerenderte Text wirkt sichtbar pixeliger als ein normaler Resolve-Text+-Titel,
auch bei Viewer-Qualitaet "Full". Font-Aufloesung als Ursache ausgeschlossen (`fc-list`
zeigt "Open Sans" sauber installiert). Naechster Schritt: `MT_Core` vs. frischer Text+-Node
per Fusion-Copy (Strg+C -> Text) diffen, um die tatsaechlich abweichenden Inputs zu finden,
statt weiter zu raten.
