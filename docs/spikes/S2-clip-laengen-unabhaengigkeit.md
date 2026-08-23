# S2 — Clip-Längen-Unabhängigkeit (F1.11)

> ANFORDERUNGEN.md F1.11: Beim Trimmen des Clips bleibt In am Anfang, Out am Ende, die
> Haltephase dazwischen dehnt sich. Kein Nachjustieren von Keyframes. §9 S2: "Anim Curves,
> Expression oder Keyframe Stretcher? Bestimmt die gesamte Timing-Architektur." **Zusammen
> mit S1 zuerst klaeren**, weil die Antwort die komplette Timing-Umsetzung von M1 festlegt.

Auch das kann ich nicht ohne Resolve pruefen. Drei Kandidaten, alle mit Unsicherheit:

## Kandidat A: Expressions gegen `comp.RenderEnd` / `Time`

Jeder Keyframe wird nicht absolut gesetzt, sondern als Expression relativ zu Clip-Start
(`0`) bzw. Clip-Ende (`comp.RenderEnd` oder ein Analogon in Fusion-Ausdruckssyntax)
formuliert. Vorteil: kein spezieller Modifier noetig, direkt in jedem `Input` als
Expression-String hinterlegbar. Risiko: die exakte Variable fuer "Ende der Timeline-Clip-
Range" innerhalb eines *Fusion-Titel-Templates auf der Edit-Page* (nicht einer freien
Fusion-Comp) ist mir nicht sicher bekannt — moeglich, dass es dort kein direktes Aequivalent
zu `comp.RenderEnd` gibt, weil die "Composition" bei einem Edit-Page-Titel implizit an die
Clip-Laenge gebunden ist und sich mit ihr automatisch skaliert (dann waere das Problem
u.U. schon durch die Systemarchitektur geloest, ohne dass man selbst etwas tun muss —
das waere die guenstigste moegliche Antwort).

## Kandidat B: Anim-Curves-Modifier

Ein `BezierSpline`/`AnimCurves`-Modifier, dessen Kurve auf einen 0..1-Bereich normiert und
dann mit der tatsaechlichen Clip-Laenge multipliziert wird. Klingt nach dem "sauberen" Weg,
aber ich kenne die Bedienung dieses Modifiers nicht gut genug, um Details vorherzusagen.

## Kandidat C: Keyframe Stretcher

In der Frage selbst als dritte Option genannt — mir als Fusion-Boardmittel nicht bekannt;
moeglich, dass es ein Community-Begriff fuer Kandidat B ist, oder ein eigenstaendiges
Werkzeug. Unklar.

## Test in der Fusion-Page

1. Text+ mit In-Animation von Hand keyframen (z.B. Opacity 0→1 in den ersten 10 Frames).
2. Titel-Template testweise als Edit-Page-Titel exportieren/anwenden, auf eine Timeline
   legen, Clip **kuerzen und verlaengern** (Trim am rechten Rand ziehen). Beobachten:
   - Bleibt die In-Animation am Anfang stehen (gut) oder verschiebt/staucht sie sich
     mit der Clip-Laenge (schlecht, genau das Problem aus F1.11)?
3. Falls sie sich mitbewegt: in der Fusion-Console `comp:GetAttrs()` bzw. innerhalb eines
   Titel-Templates verfuegbare Zeit-/Laengen-Variablen explorieren (`print(comp.RenderStart,
   comp.RenderEnd)` in der Konsole ausprobieren, waehrend der Titel-Clip aktiv ist).
4. Falls es einen Anim-Curves- oder aehnlich benannten Modifier im Rechtsklick-Menu eines
   Keyframe-Parameters gibt: kurz reinschauen, welche Optionen er bietet.

## Rueckmeldung, die ich brauche

- Verhaelt sich ein simples handgekeyframtes Titel-Template beim Trimmen schon "richtig"
  (Clip-relativ) oder "falsch" (absolut, Frames verschieben sich)? Das ist die wichtigste
  einzelne Beobachtung — sie entscheidet, ob F1.11 mit einem Griff geloest ist oder eine
  eigene Loesung (Expression oder Modifier) braucht.
- Falls falsch: was steht bei `comp:GetAttrs()` zu Render-Start/-Ende, waehrend der Titel
  aktiv ist? Und: welche Modifier bietet Fusion beim Rechtsklick auf einen Keyframe-Parameter
  an (Liste reicht)?
