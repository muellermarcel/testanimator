# S4 — Kann ein Modifier-Fuse Parameter anderer Nodes einmalig setzen und loslassen?

> ANFORDERUNGEN.md §9 S4 / F2.5-F2.7: entscheidet zwischen zwei Bauweisen fuer den
> Style-Dropdown. Der Autor empfiehlt in §4/M2 explizit die Fuse-Variante ("Zweiteres
> erfuellt F2.7 und ist der Weg, den ich empfehle"), weil sie erlaubt, dass Style-Parameter
> nach dem Anwenden frei nachjustierbar bleiben (F2.7) statt dauerhaft von einer Expression
> gesperrt zu sein.

## Meine Einschaetzung

Fusion-Modifier laufen normalerweise **jeden Frame neu** (sie sind Teil des Auswertungs-
graphen, kein Einmal-Skript). Ein Modifier, der einmalig einen Wert setzt und sich danach
"selbst entfernt" bzw. keine weiteren Frames mehr beeinflusst, ist deshalb kein triviales
Standardverhalten — es gibt zwei plausible Umsetzungen, beide ungeprueft:

1. **Callback-basiert**: Der Fuse reagiert nur auf `OnInputChanged` bzw. einen aehnlichen
   Lifecycle-Hook, wenn der Dropdown-Wert sich aendert, schreibt dann per Skript-API die
   Zielwerte in die echten Parameter (z.B. `tool.Red1 = 0.8`) und tut sonst nichts — er
   bliebe zwar als Modifier-Node im Graph liegen, wuerde aber pro Frame keine Werte mehr
   ueberschreiben, weil er nur im `OnInputChanged`-Callback aktiv wird, nicht in `Process`.
2. **Set-and-detach**: Der Fuse setzt die Werte einmalig und trennt danach seine eigene
   Verbindung zum Zielparameter (z.B. via `tool:ConnectInput(...)` mit `nil`), sodass er
   sich effektiv selbst "ausklinkt" und der Zielparameter danach ein stinknormaler, frei
   editierbarer Wert ist (nicht mehr an den Modifier gebunden). Das erfuellt F2.7 am
   saubersten, ist aber die Variante, bei der ich am wenigsten sicher bin, ob Fusions Lua-API
   das so hergibt (Stichwort: `Modifier`-Klasse vs. `CT_Modifier`-Registrierung, siehe
   ANFORDERUNGEN §6 "Dateiformate").

## Test in der Fusion-Page (kleiner Wegwerf-Fuse)

Kein produktiver Code, nur ein 10-Zeilen-Test-Fuse:

```lua
FuRegisterClass("MT_SpikeS4", CT_Modifier, {
    REGS_Name = "MT Spike S4",
    REGS_Category = "MotionType/Spikes",
})

function Create()
end

function NotifyChanged(inp, param, time)
    -- hier ausprobieren: kann von hier aus ein Wert auf einem ANDEREN Tool gesetzt werden,
    -- und bleibt er danach stehen, auch wenn dieser Modifier weiter im Graph haengt?
end
```

1. Diese Datei nach `~/.local/share/DaVinciResolve/Fusion/Fuses/MT_SpikeS4.fuse` kopieren
   (von Hand, ausnahmsweise — es ist ein Wegwerf-Spike, keine Produktionsdatei, siehe
   CLAUDE.md Regel 3, die sich auf `.setting` im Zielverzeichnis bezieht, nicht auf
   Einweg-Spikes).
2. In der Fusion-Console `bmd.readfile`/Reload oder Resolve-Neustart, dann als Modifier auf
   einen beliebigen Input eines zweiten Test-Tools anwenden.
3. Ausprobieren, ob und wie sich aus `NotifyChanged` heraus ein fremder Parameter setzen
   laesst (z.B. `comp:FindTool("MT_Test"):SetInput("Red1", 0.5)` in etwa dieser Form —
   exakte Methode unbekannt, das ist Teil des Spikes).
4. Pruefen: bleibt der gesetzte Wert stehen, wenn man die Zeit-Leiste bewegt (Play/Scrub)?

## Rückmeldung, die ich brauche

- Geht das ueberhaupt (welche Methode/welcher Callback hat funktioniert)?
- Bleibt der Wert danach frei editierbar (F2.7), oder wird er jeden Frame vom Modifier
  zurueckgesetzt?
- Falls es nicht geht: dann fallen wir auf die Expression-Variante zurueck (Werte per
  Nummer-Lookup, aber nicht mehr frei nachjustierbar) — das waere eine Abweichung von F2.7,
  die ich vor M2 mit dir absprechen wuerde.
