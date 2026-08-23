# MotionType — Anforderungen

> Arbeitstitel. Text-Animator-Plugin für DaVinci Resolve, Eigenbau, privater Gebrauch.
> Stand: 22.08.2026 · Status: Entwurf v0.1 · Node-Präfix: `MT_`

---

## 1. Ziel und Rahmen

Ein **einzelnes** Fusion-Template, das im Edit-Page-Inspector bedient wird und Text pro
Buchstabe, Wort oder Zeile animiert — ohne dass man dafür in die Fusion-Page wechseln muss.
Kein Ordner voller 50 Einzelpresets, sondern ein Node mit Parametern.

| Rahmenbedingung | Festlegung |
|---|---|
| Nutzung | Rein privat, keine Weitergabe, kein Verkauf |
| Plattformen | Linux (Fedora), Windows, macOS |
| Resolve-Versionen | 20.x und 21.x, Free **und** Studio |
| Technik | Fusion-Macro (`.setting`) + Lua-Fuses, gebündelt als `.drfx` |
| Bedienung | Primär Edit-Page-Inspector, sekundär Fusion-Page |

### Nicht-Ziele

Bewusst ausgeschlossen, um den Scope zu halten:

- Kein Installer mit GUI, keine Lizenzprüfung, kein Update-Mechanismus
- Keine mitgelieferten Fonts (private Nutzung → System-Fonts reichen, keine Lizenzfragen)
- Kein OFX/C++-Anteil (Begründung siehe 3.2)
- Keine RTL-/Arabic-Shaping-Sonderbehandlung in v1 (Backlog)
- Kein Nachbau fremder Presets, Namen oder Assets — nur eigene Umsetzung des Konzepts

---

## 2. Meilensteine

Reihenfolge nach deiner Priorisierung. Jeder Meilenstein ist für sich benutzbar.

| MS | Inhalt | Abnahme |
|---|---|---|
| **M0** | Spikes / Machbarkeit (siehe §9) | Alle offenen technischen Fragen beantwortet |
| **M1** | Animations-Engine (Letter/Word/Line) | Text tippen, Modus wählen, Timing setzen → läuft |
| **M2** | Style-Tab + Preset-Dropdown | 10–15 fertige Looks per Dropdown umschaltbar |
| **M3** | Character-Level-Styling | Ein Wortbereich hat eigene Farbe/Outline |
| **M4** | Counter / Zahlen-Animation | Zahl zählt hoch, mit Prefix/Suffix/Trennzeichen |
| **Backlog** | Live Motion (Sway/Shake/Scale), Voice-Sync, i18n | — |

---

## 3. Architektur

### 3.1 Bausteine

```
MotionType.drfx  (ZIP mit Fusion-Ordnerstruktur)
├── Edit/Titles/MotionType.setting      ← das Macro (Edit-Page-Titel)
├── Edit/Titles/MotionType.png          ← Icon für die Effects Library
├── Fusion/MotionType.setting           ← gleiches Macro für die Fusion-Page
└── Fuses/                              ← Modifier-Fuses  ⚠ Ablage in M0 verifizieren
    ├── MT_Stagger.fuse                 ← Timing-/Easing-Rechner
    ├── MT_StylePreset.fuse             ← Style-Nummer → Parametersatz
    └── MT_Counter.fuse                 ← Zahlformatierung → String (M4)
```

Das Macro kapselt einen Text+-Node samt Follower-Modifier und nachgelagerten
Transform-/Blur-/Glow-Nodes. Die Fuses sind **Modifier**, keine Bild-Nodes: sie berechnen
Werte und schreiben sie in Parameter, statt Pixel anzufassen. Das hält den Node-Graph flach —
und ein flacher Graph ist der eigentliche Grund, warum solche Plugins schnell rendern.

### 3.2 Warum kein OFX

Drittanbieter-OFX-Plugins setzen in Resolve praktisch immer Studio voraus, und du bräuchtest
drei separate C++-Builds plus eine eigene Textrasterung (FreeType + HarfBuzz). Für ein
privates Projekt ist das Verhältnis Aufwand zu Nutzen katastrophal. Der Macro-plus-Fuse-Weg
kostet null Build-Toolchain und läuft überall gleich, weil Lua interpretiert wird.

### 3.3 Node-Graph (Zielbild M1)

```
MT_Stagger (Modifier) ──┐
                        ↓
Text+ ── Follower ── Transform ── Blur ── Merge(Background) ── MediaOut
  ↑                                 ↑
  └── Style-Parameter ──────────────┘
```

Die eigentliche Animationsarbeit macht der **Follower-Modifier** von Fusion. Er kann seit
Resolve 19 nicht mehr nur zeichenweise, sondern auch wort- und zeilenweise arbeiten. Das ist
das Herzstück von M1 — und es muss nicht selbst gebaut werden, sondern nur sauber verpackt
und nach außen gereicht.

### 3.4 Inspector-Aufbau

Tabs entstehen über das `Page`-Attribut der `InstanceInput`-Einträge im Macro. Ziel:

| Tab | Inhalt |
|---|---|
| **Text** | Textfeld, Font, Größe, Ausrichtung, Layout (Point/Box), Zeilenabstand |
| **Animate** | Scope, Richtung, Timing, Easing, In/Out, Effektstapel (Blur/Zoom/Rotation) |
| **Style** | Preset-Dropdown, Fill/Gradient, Outline, Shadow, Letter Spacing |
| **Advanced** | Fast Playback, Motion Blur, Seed, Debug-Ausgabe |

Regel: Nicht mehr als etwa 30 sichtbare Controls gleichzeitig. Alles, was zu einem Effekt
gehört, wandert hinter einen `ControlGroup`-Header und ist per Checkbox ein-/ausklappbar.

---

## 4. Funktionale Anforderungen

### M1 — Animations-Engine

| ID | Anforderung |
|---|---|
| F1.1 | Textfeld im Inspector, mehrzeilig, Zeilenumbrüche werden respektiert |
| F1.2 | Font-Auswahl, Größe, Tracking, Zeilenabstand, Ausrichtung (links/zentriert/rechts) |
| F1.3 | Layout-Modus **Point** (freier Text) und **Box** (Umbruch an Box-Breite) |
| F1.4 | **Scope**: Per Letter / Per Word / Per Line, umschaltbar per Dropdown |
| F1.5 | **In-Animation** mit einzeln zuschaltbaren Kanälen: Opacity, Position (X/Y), Scale, Rotation, Blur |
| F1.6 | **Richtungs-Presets**: Up, Down, Left, Right, Random — setzen Position/Rotation sinnvoll vor |
| F1.7 | **Timing**: Startpunkt, Dauer pro Element, Versatz zwischen Elementen (Stagger) |
| F1.8 | **Reihenfolge**: Left-to-Right, Right-to-Left, Random, Center-Out |
| F1.9 | **Easing**: mindestens Linear, Ease In, Ease Out, Ease In/Out, Back, Bounce |
| F1.10 | **Out-Animation**: separat zuschaltbar, Parameter spiegelbar aus In, verankert am Clip-Ende |
| F1.11 | **Clip-Längen-Unabhängigkeit**: Beim Trimmen des Clips bleibt In am Anfang, Out am Ende, die Haltephase dazwischen dehnt sich. Kein Nachjustieren von Keyframes. |
| F1.12 | Optionaler Motion Blur, standardmäßig **aus** |
| F1.13 | Textänderung invalidiert die Animation nicht — neue Buchstaben erben das Timing-Schema |

F1.11 ist die Anforderung, an der die meisten selbstgebauten Templates scheitern. Umsetzung
entweder über den Anim-Curves-Modifier oder über Expressions gegen `comp.RenderEnd`. In M0 klären.

### M2 — Styles

| ID | Anforderung |
|---|---|
| F2.1 | **Fill**: Volltonfarbe oder Verlauf (2 Stops, Winkel, Position) |
| F2.2 | **Outline**: Breite, Farbe, Deckkraft, Position (innen/außen/mittig) |
| F2.3 | **Shadow**: Versatz X/Y, Weichzeichnung, Farbe, Deckkraft |
| F2.4 | **Erode/Dilate** auf die Glyphen |
| F2.5 | **Style-Dropdown** mit vordefinierten Looks; eine Auswahl setzt alle Style-Parameter |
| F2.6 | Style-Definitionen liegen als JSON im Repo und werden beim Build ins Macro generiert |
| F2.7 | Nach Anwenden eines Styles bleiben alle Parameter frei nachjustierbar |
| F2.8 | **Fast Playback**: Checkbox, die Blur/Shadow/Motion Blur bei der Wiedergabe umgeht, den Render aber unangetastet lässt |

Zu F2.5: Zwei Bauweisen sind möglich — entweder Expressions, die aus einer Nummer einen
Parametersatz nachschlagen (elegant, aber die Werte sind dann nicht mehr frei editierbar),
oder ein Fuse, der bei Änderung des Dropdowns die Parameter **einmalig setzt** und danach
loslässt. Zweiteres erfüllt F2.7 und ist der Weg, den ich empfehle.

### M3 — Character-Level-Styling

| ID | Anforderung |
|---|---|
| F3.1 | Ein Zeichenbereich (Start-/End-Index oder Wortnummer) bekommt eigene Fill-Farbe |
| F3.2 | Zusätzlich eigenes Outline und eigene Deckkraft für diesen Bereich |
| F3.3 | Bis zu 3 unabhängige Bereiche |
| F3.4 | Das Styling überlebt eine Textänderung, solange die Indizes noch existieren |
| F3.5 | Der Bereich animiert normal mit — kein separates Textobjekt |

⚠ Höchstes technisches Risiko im Projekt. Fusion kann Character-Level-Styling intern, aber ob
sich das aus dem Edit-Page-Inspector heraus ansteuern lässt, ist offen. Fallback: drei
gestapelte Text+-Instanzen mit synchronisiertem Layout — funktioniert, kostet aber Performance
und F3.4 wird wackelig.

### M4 — Counter

| ID | Anforderung |
|---|---|
| F4.1 | Start- und Zielwert, Dauer, Easing |
| F4.2 | Dezimalstellen (0–4), Rundungsverhalten definiert |
| F4.3 | Prefix und Suffix als freie Strings (`€`, `%`, `k`, `Abonnenten`) |
| F4.4 | Tausendertrennzeichen wählbar: keins, Punkt, Komma, Leerzeichen |
| F4.5 | Alle Style- und Motion-Optionen aus M1/M2 gelten auch für den Counter |
| F4.6 | Umschaltung Text-Modus ↔ Counter-Modus per Dropdown im selben Node |

Umsetzung: `MT_Counter.fuse` als Modifier auf dem `StyledText`-Input des Text+-Nodes. Ein
Modifier-Fuse, der einen String zurückgibt, ist in Fusion vorgesehen und gut dokumentiert.

---

## 5. Nicht-funktionale Anforderungen

| ID | Anforderung |
|---|---|
| N1 | **Auflösungsunabhängig**: identischer Look in 1080p, 4K und vertikal 9:16. Alle Größen relativ, keine Pixelwerte. |
| N2 | **Playback**: mit Fast Playback aktiv flüssiges Scrubbing bei 1080p auf der Referenzmaschine |
| N3 | **Render**: spürbar schneller als ein handgebauter Node-Baum mit gleichem Look; Zielwert in M0 messen und festschreiben |
| N4 | **Stabilität der Parameternamen**: Ein `InstanceInput` wird nach der ersten Nutzung in einem echten Projekt **nie umbenannt oder gelöscht**. Sonst verlieren bestehende Timelines ihre Einstellungen. Nur Anhängen ist erlaubt. |
| N5 | **Identisches Verhalten auf allen drei OS** — insbesondere Font-Rendering (Fedora nutzt fontconfig, Windows und macOS eigene Stacks) |
| N6 | **Reproduzierbarer Build**: `.drfx` wird aus dem Repo gebaut, nie von Hand editiert |
| N7 | Kein einziger Fusion-Node im Macro heißt wie ein Standard-Node — alles mit `MT_` präfixen, sonst Kollisionen |

---

## 6. Technische Rahmenbedingungen

### Installationspfade

| OS | Templates-Verzeichnis |
|---|---|
| **Linux** | `~/.local/share/DaVinciResolve/Fusion/Templates/Edit/Titles` |
| **Windows** | `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\Titles` |
| **macOS** | `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/Edit/Titles` |

Fuses liegen analog unter `.../Fusion/Fuses/`. Ein `.drfx` ist technisch nur ein ZIP mit
genau dieser Ordnerstruktur und geänderter Endung — also vollständig scriptbar.

### Dateiformate

- `.setting` — Fusion-eigenes Format, Lua-ähnliche verschachtelte Tabellen, reiner Text.
  Gut generierbar, aber empfindlich: ein fehlendes Komma und Resolve lädt den Node kommentarlos leer.
- `.fuse` — reines Lua. Registrierung über `FuRegisterClass(...)`, für Modifier mit `CT_Modifier`.
- Beides ist versionierbar und diffbar → git-tauglich.

### Scripting-API (für Tests, nicht fürs Rendering)

Resolves Python-API liegt unter `/opt/resolve/Developer/Scripting` (Linux) bzw. den
äquivalenten Pfaden auf Win/macOS. Damit lassen sich Testprojekte automatisch aufbauen und
Einzelframes rendern — die Grundlage der Regressionstests in §8.

---

## 7. Repo-Struktur

```
motiontype/
├── CLAUDE.md                  ← Arbeitsanweisung für Claude Code
├── ANFORDERUNGEN.md           ← dieses Dokument
├── src/
│   ├── macro/
│   │   ├── motiontype.tmpl.setting   ← Template mit Platzhaltern
│   │   └── controls.yaml             ← Inspector-Definition (Quelle der Wahrheit)
│   ├── fuses/
│   │   ├── MT_Stagger.fuse
│   │   ├── MT_StylePreset.fuse
│   │   └── MT_Counter.fuse
│   └── styles/
│       ├── _schema.json
│       └── *.json                    ← je ein Style
├── tools/
│   ├── build.py               ← controls.yaml + styles → .setting → .drfx
│   ├── validate.py            ← parst .setting, prüft Syntax & Referenzen
│   ├── install.py             ← erkennt OS, kopiert an den richtigen Ort
│   └── smoketest.py           ← Resolve-API: Testprojekt + Frame-Render
├── tests/
│   └── golden/                ← Referenzframes pro Style
└── dist/
    └── MotionType.drfx
```

Keine externen Python-Abhängigkeiten. Nur Standardbibliothek, damit `build.py` auf allen drei
Systemen ohne venv läuft.

---

## 8. Test- und Abnahmestrategie

Drei Ebenen, weil man Fusion-Verhalten nicht sinnvoll unit-testen kann:

1. **Statisch** (automatisch, in Sekunden): `validate.py` parst das erzeugte `.setting`, prüft
   dass jeder `InstanceInput` auf einen existierenden Node und Parameter zeigt, dass keine
   Namen doppelt sind und dass N4 eingehalten wurde (Diff gegen die Namensliste des letzten Builds).
2. **Smoke** (automatisch, ~1 Minute): `smoketest.py` startet über die Resolve-API ein
   Testprojekt, legt den Titel auf die Timeline, setzt jeden Parameter einmal auf Min und Max
   und rendert je einen Frame. Findet Abstürze und schwarze Frames.
3. **Visuell** (manuell, durch dich): Referenz-Timeline mit einem Clip pro Style. Vorher/Nachher
   vergleichen. Hier entscheidet sich, ob es gut *aussieht* — das kann keine Automatik.

Ebene 1 und 2 laufen vor jedem Commit. Ebene 3 vor jedem Meilenstein-Abschluss.

---

## 9. M0 — Spikes vor dem Bauen

Jeder Spike ist eine kleine, wegwerfbare Datei. Ziel ist eine Antwort, kein Code.

| # | Frage | Warum kritisch |
|---|---|---|
| S1 | Kann der Follower-Modifier in Resolve 20/21 wirklich per Wort und per Zeile? Wie heißen die Parameter exakt? | Ohne das kippt M1 komplett |
| S2 | Wie erreicht man Clip-Längen-Unabhängigkeit (F1.11)? Anim Curves, Expression oder Keyframe Stretcher? | Bestimmt die gesamte Timing-Architektur |
| S3 | Lassen sich Fuses in ein `.drfx` bündeln, oder müssen sie separat installiert werden? | Bestimmt, ob `install.py` einen oder zwei Wege braucht |
| S4 | Kann ein Modifier-Fuse Parameter eines anderen Nodes **einmalig setzen** und dann loslassen (F2.7)? | Entscheidet zwischen den zwei Preset-Bauweisen |
| S5 | Ist Character-Level-Styling aus dem Edit-Inspector heraus steuerbar? | Entscheidet, ob M3 machbar ist oder auf den Fallback ausweicht |
| S6 | Wie viel schneller ist der flache Graph gegenüber einem naiven Aufbau? Referenzwert für N3. | Sonst optimieren wir ins Blaue |

**S1 und S2 zuerst.** Beide sind in je einer Stunde in der Fusion-Page beantwortbar, und beide
können den Bauplan noch umwerfen.

---

## 10. Offene Punkte

Annahmen, die ich getroffen habe — bitte korrigieren, wo sie nicht stimmen:

- Testsystem ist Fedora Linux mit DaVinci Resolve 21 **Studio** (bestätigt) — Windows und
  macOS sind zusätzliche Testsysteme, sofern vorhanden
- Fusion-Vorkenntnisse: grundlegend, aber kein täglicher Umgang mit Macros und Expressions
- Zielauflösung primär 1080p und 9:16 vertikal
- Kein Bedarf an nicht-lateinischen Schriften in v1
