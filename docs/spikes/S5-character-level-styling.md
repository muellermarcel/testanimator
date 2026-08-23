# S5 — Character-Level-Styling aus dem Edit-Inspector steuerbar?

> ANFORDERUNGEN.md §9 S5 / §4 M3: "Höchstes technisches Risiko im Projekt." Entscheidet, ob
> M3 wie spezifiziert machbar ist oder auf den beschriebenen Fallback (drei gestapelte
> Text+-Instanzen) ausweichen muss. Niedrigste Prioritaet der Spikes — erst relevant, wenn
> M1/M2 stehen — aber hier dokumentiert, damit die Frage nicht verloren geht.

## Bekannt (aus ANFORDERUNGEN, nicht von mir verifiziert)

Fusion kann Character-Level-Styling **intern** (Text+ hat ein Feature fuer
Zeichenbereich-Formatierung, z. B. ueber "Character Style"/Text-Ranges im Text+-Panel selbst
— in etlichen Fusion-Tutorials als Rich-Text-aehnliche Funktion im Text+ gezeigt). Offen ist
nur, ob sich das von **außen**, also ueber `InstanceInput`/`UserControls` im Macro und damit
im Edit-Page-Inspector, ansteuern laesst — oder ob es nur manuell im Text+-Panel in der
Fusion-Page bedienbar ist und sich nicht auf einzelne, per Skript adressierbare Inputs
abbilden laesst.

## Test in der Fusion-Page

1. Text+-Node mit mehrwoertigem Text anlegen. Im Text+-Panel nach einer Moeglichkeit suchen,
   einen Zeichenbereich zu markieren und ihm eine eigene Farbe/Outline zu geben (oft ueber
   ein "Character"-oder "Range"-Untermenu, oder durch Markieren von Text direkt im
   StyledText-Editorfeld).
2. Falls gefunden: pruefen, WIE dieser Bereich intern gespeichert wird. Node per Copy (siehe
   S1, Schritt "Rueckmeldung") als Text kopieren und im `.setting`-Textformat anschauen —
   taucht der Bereich dort als eigener, benannter Sub-Parameter auf (gut — dann liesse er
   sich potenziell per `InstanceInput` nach aussen reichen) oder ist er in einem
   undurchsichtigen Blob (z. B. einem einzelnen String-Attribut mit eingebetteten
   Steuerzeichen) verpackt (schlecht — dann ist er vermutlich nicht sauber pro Bereich
   ansteuerbar)?
3. Falls (2) "Blob": kurz pruefen, ob sich wenigstens der ganze Blob als ein einzelner
   `InstanceInput` durchreichen liesse (dann waere Bereichs-Styling nur ueber einen
   Freitext-/Rich-Text-Editor im Inspector moeglich, nicht ueber die in F3.1 gewuenschten
   Start-/End-Index-Felder).

## Rückmeldung, die ich brauche

- Existiert Character-/Range-Styling im Text+-Panel ueberhaupt, ja/nein, und wie heisst die
  Funktion im UI?
- Ist sie ein sauber benannter Sub-Parameter oder ein Blob (siehe oben)?

## Falls das Ergebnis negativ ist

Dann bauen wir M3 direkt nach dem in ANFORDERUNGEN §4 M3 beschriebenen Fallback: drei
gestapelte, layout-synchronisierte Text+-Instanzen statt echtem Character-Level-Styling. Das
ist bereits jetzt der Plan B, keine neue Entscheidung noetig, falls S5 negativ ausfaellt.
