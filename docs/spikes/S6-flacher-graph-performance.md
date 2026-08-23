# S6 — Wie viel schneller ist der flache Graph? (Referenzwert fuer N3)

> ANFORDERUNGEN.md §9 S6 / N3: "Render: spürbar schneller als ein handgebauter Node-Baum mit
> gleichem Look; Zielwert in M0 messen und festschreiben. Sonst optimieren wir ins Blaue."
> Niedrigste Prioritaet unter den Spikes — braucht ein fertiges Vergleichsbeispiel, macht
> also erst nach M1/M2 Sinn (ein leeres Platzhalter-Macro zu benchmarken waere bedeutungslos).

## Vorgehen, sobald M1/M2 einen ersten echten Look liefern

1. Zwei Compositions mit **identischem visuellen Ergebnis** bauen:
   - "naiv": ein handgebauter Node-Baum, wie ihn ein Tutorial ohne Ruecksicht auf
     Nodeanzahl zeigen wuerde (mehrere verschachtelte Merges, redundante Transforms,
     getrennte Blur-Passes pro Buchstabe o.ae.).
   - "MotionType": derselbe Look ueber das flache MotionType-Macro.
2. Beide auf derselben Timeline, gleiche Aufloesung (erst 1080p, dann 9:16 vertikal gemaess
   ANFORDERUNGEN §10 "Zielaufloesung"), gleiche Clip-Laenge.
3. Render-Zeit vergleichen: entweder ueber "Render in Place"/Deliver-Page-Job-Zeiten, oder
   simpler durch Scrubben mit Cache aus und Frame-Zeiten in der Statuszeile ablesen.
4. Zielwert (laut N3 "spuerbar schneller") als konkrete Zahl hier festhalten, sobald
   gemessen — z. B. "MotionType X% schneller bei 1080p auf <Maschine>".

## Referenzmaschine

Fedora Linux, DaVinci Resolve 21 Studio (bestaetigt vom Nutzer, siehe ANFORDERUNGEN §10).
CPU/GPU-Daten der Maschine hier ergaenzen, sobald bekannt — noetig, um die Zahl spaeter
einordnen zu koennen.

## Status

Noch nicht messbar — wartet auf einen ersten fertigen Look aus M1/M2. Diese Datei ist ein
Platzhalter, der die Messmethode festlegt, nicht das Ergebnis.
