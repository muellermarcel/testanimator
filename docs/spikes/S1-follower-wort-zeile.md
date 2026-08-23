# S1 — Follower-Modifier: wirklich per Wort/Zeile, und wie heißen die Parameter?

> ANFORDERUNGEN.md §9: "Kann der Follower-Modifier in Resolve 20/21 wirklich per Wort und
> per Zeile? Wie heißen die Parameter exakt? — Ohne das kippt M1 komplett." **Zuerst klaeren.**

Das ist der wichtigste offene Punkt im ganzen Projekt. Ich habe kein Resolve und kann den
Follower-Modifier nicht selbst oeffnen — dieser Spike **muss** von Hand in der Fusion-Page
gemacht werden. Alles, was ich hier schreibe, ist Hypothese aus allgemeinem Wissen ueber
Fusion, keine verifizierte Aussage (CLAUDE.md Regel 1).

## Meine Hypothese (ungeprueft)

- Ein `Follower`-Modifier wird auf den `Text+`-Node gelegt (Rechtsklick auf einen Input wie
  `Sway` oder ueber "Modify With..." im Text+-Toolbar-Bereich, oder ueber "Ctrl+F"/Toolbar-
  Icon — genaue UI-Aktion unbekannt).
- Er hat vermutlich einen Modus-Schalter mit Werten in der Art "Characters" / "Words" /
  "Lines" (englische Originalbegriffe wahrscheinlich anders, evtl. `SpreadRandom`,
  `RangeStart/RangeEnd`, `SpreadInterval` als tatsaechliche Input-IDs — reine Vermutung).
- Timing/Stagger vermutlich ueber eine Kombination aus `SquiggleSeed`, `TrackDelayEnable`,
  `TrackDelay` o.ae. — auch das ist geraten, nicht recherchiert.

**Nichts davon in `controls.yaml` oder `build.py` uebernehmen, bevor es bestaetigt ist.**

## Test in der Fusion-Page (ca. 1 Stunde laut ANFORDERUNGEN)

1. Neue Composition in der Fusion-Page, `Text+`-Node anlegen, etwas mehrzeiligen Text mit
   mehreren Woertern eintippen.
2. Follower-Modifier suchen und auf den Text+ anwenden (ueber welchen Menuepunkt genau?
   Das selbst ist schon Teil der Antwort, bitte notieren).
3. Im Inspector/Modifier-Panel alle sichtbaren Parameter durchgehen. Fuer jeden:
   - Anzeigename im UI
   - **Internen Namen**: Rechtsklick auf den Parameter → "Copy" oder Hover-Tooltip zeigt oft
     den Input-ID; alternativ in der Konsole `comp.ActiveTool.Follower.Input:GetAttrs()`
     o.ae. probieren, oder mit der rechten Maustaste → "Edit Expression" oeffnet ein Feld,
     das oft den echten Namen zeigt.
   - Wertebereich, Default
4. Konkret pruefen: gibt es einen Modus-Umschalter fuer "pro Zeichen" vs. "pro Wort" vs.
   "pro Zeile"? Wie heisst er, welche Werte nimmt er an?
5. Ein bisschen herumspielen: Text stufenweise ein-/ausblenden lassen, einmal pro Zeichen,
   einmal pro Wort, einmal pro Zeile einstellen — sieht das visuell nach dem erwarteten
   Stagger-Effekt aus?

## Rueckmeldung, die ich brauche

- Liste der tatsaechlichen Input-Namen (so viele wie du findest) mit Wertebereich/Default.
- Ob "pro Wort" und "pro Zeile" ueberhaupt existieren, oder nur "pro Zeichen" (dann
  bräuchten Wort/Zeile eine eigene Loesung, z.B. ueber `Text Region`/mehrere Follower
  gestapelt — das würde F1.4 grundlegend anders bauen).
- Falls moeglich: ein Export des Test-Setups als `.setting` (Fusion-Page → Rechtsklick auf
  den Node → "Copy" → in einen Text-Editor einfuegen), das zeigt mir die echten Parameter
  im Klartext und ist die zuverlaessigste Antwort auf diesen Spike.
