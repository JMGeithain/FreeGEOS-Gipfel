# Gipfelglück für FreeGEOS

**Hilfe neu gesetzt (2. Januar 2027):** Inhaltsverzeichnis mit eingerückten blauen Pfeilen, Schrift und Abstände wie in den Originalhilfen. Die Taste F1 und das Fragezeichen öffnen sie wie bisher. Am Programm ändert sich nichts, es genügt, `fertig/GIPFELH.000` nach `USERDATA\HELP` zu kopieren. Der Text steht in `hilfe/gipfelglueck.txt`, gebaut wird mit
`python3 tools/hilfe.py hilfe/gipfelglueck.txt "Gipfelglueck Hilfe" fertig/GIPFELH.000`.

**Version 1.1.3 (29. Dezember 2026):** Ursache der Schraffur im Info-Fenster behoben: Der GString des Info-Logos fehlte die Endemarke `GSEndString()`. Minimal-App unter ISUI 1280×1024: ohne Endemarke 8/8 Varianten mit Artefakten, mit Endemarke zweimal 5× pixelgleich sauber, Logo sichtbar und transparent. Nur diese eine Zeile im Logo plus Versionsnummer geändert, sonst unverändert. Von Johannes bestätigt und hochgeladen.

Ein Kartenspiel nach dem Phasen-Prinzip: Zehn Etappen aus Drillingen, Folgen und
Farben führen vom Tal auf den Gipfel. Murmeltier (das bist du), Fuchs, Steinbock
und Dachs wandern nach jeder geschafften Etappe ein Stück den Berg hinauf. Du
spielst gegen einen bis drei Computer in drei Stärken.

![Gipfelglück in FreeGEOS](bilder/gipfelglueck.gif)

| 1024 x 768, 64K Farben | Auf dem Gipfel | VGA, 16 Farben |
|---|---|---|
| ![Spiel](bilder/spiel.png) | ![Gipfel](bilder/gipfel.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/gipfel.geo` in den Ordner `WORLD` kopieren und **Gipfelglück** öffnen.
`gipfelec.geo` ist die Fehlerprüf-Version.

Die echte Hilfe `fertig/GIPFELH.000` (Langname „Gipfelglueck Hilfe“ – so
steht er im Programm) in den Ordner `USERDATA\HELP` kopieren; sie öffnet
sich mit F1 oder dem Fragezeichen in der Titelleiste und zeigt zuerst die
Inhaltsseite (TOC) mit anklickbaren Themen. Quelle ist
`hilfe/gipfelglueck.txt`.

![Gipfelglück Hilfe](bilder/hilfe-f1.png)

## Regeln

108 Karten: die Zahlen 1 bis 12 in vier Farben, jede zweimal, dazu 8 Sonnen und
4 Regenwolken. Jeder bekommt zehn.

1. **Nimm** eine Karte, vom Stapel oder die offene.
2. **Leg** deine Etappe **aus**, sobald du alles dafür hast. Danach darfst du
   weitere Karten an alle ausgelegten Gruppen **anlegen**.
3. **Wirf** eine Karte ab.

- Die Sonne ersetzt jede Zahlenkarte. Jede Gruppe braucht wenigstens eine echte.
- Wer eine Regenwolke abwirft, lässt einen Mitspieler einmal aussetzen. Aufnehmen
  kann man sie nicht.
- Die Runde endet, wenn jemand keine Karten mehr hat. Wer ausgelegt hat, kommt
  zur nächsten Etappe; die anderen versuchen dieselbe noch einmal.
- Übrige Karten zählen Strafpunkte: 1 bis 9 je 5, 10 bis 12 je 10, Regenwolke 15,
  Sonne 25.
- Steht jemand auf dem Gipfel, ist das Spiel aus. Von denen, die oben sind,
  gewinnt der mit den wenigsten Strafpunkten.

| Etappe | Aufgabe | Etappe | Aufgabe |
|---|---|---|---|
| 1 Talwiese | 2 Drillinge | 6 Almrausch | 7 Karten einer Farbe |
| 2 Mühlbach | Viererfolge, Drilling | 7 Langer Grat | Neunerfolge |
| 3 Blumenwiese | 6 Karten einer Farbe | 8 Zwillingsfels | 2 Vierlinge |
| 4 Waldweg | Siebenerfolge | 9 Adlerhorst | Dreierfolge, Fünfling |
| 5 Zwei Kehren | 2 Viererfolgen | 10 Gipfel | 3 Drillinge |

Die Aufgaben stehen als kleine Tabelle `stages` oben in `gpregel.goh`; die
Texte dazu (`StrEt1` ...) in `gipfel.goc`.

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Klick auf Stapel oder offene Karte (S, O) | Karte nehmen |
| Karte ziehen | ablegen, anlegen oder in der Hand umordnen |
| Klick auf Karte, dann auf goldenen Rahmen | dasselbe ohne Ziehen |
| Auslegen (A) | Etappe auslegen |
| Pfeile links/rechts, hoch, Eingabe | Karte wählen, anlegen, ablegen |
| Ordnen (F) | nach Zahl, nach Farbe |
| H, E, R | Tipp, Etappen, Statistik |
| 1, 2, 3 | wen die Regenwolke trifft |
| N oder F2, T, G, V | neues Spiel, Töne, Blinzeln, volle Fenstergröße |
| F1 oder Fragezeichen | Hilfe |

Ein angefangenes Spiel wird beim Beenden gesichert und beim nächsten Start
fortgesetzt. Spielstand, Statistik und Mitspieler stehen in `USERDATA\GIPFEL.DAT`, die Optionen in `GEOS.INI` unter `[Gipfelglueck]`.

## Quelltext

| Datei | Inhalt |
|---|---|
| `gipfel.goc` | Klassen, Menüs, Dialoge, Zustand, Nachrichten – **hier anfangen** |
| `gpregel.goh` | Karten, Etappen, Regeln, Computergegner |
| `gplogik.goh` | Spielablauf, Eingaben |
| `gplauf.goh` | Aufteilung des Fensters, Bewegung |
| `gpbild.goh` | Tisch und Berg, was sich darauf geändert hat |
| `gptafel.goh` | Seitentafel und Tafel |
| `gpmal.goh`, `gpasm.h` | Bilder im Speicher zusammensetzen, Karten drehen und wenden |
| `gpton.goh` | Klänge |
| `gpdaten.goh` | Farben und Bilder; erzeugt von `tools/make_daten.py` |
| `gpicon.goh` | Programmsymbol; erzeugt von `tools/make_icon.py` |
| `datei.goh` | Datenblöcke in `USERDATA\GIPFEL.DAT`; in mehreren Programmen gleich |

Alle Texte liegen in Ressourcen und lassen sich im ResEdit übersetzen. Schrift
ist die Systemschrift. Kennung `GIPF`, Hersteller-ID 16506.

## Bauen

```
copy Gipfelglueck %LOCAL_ROOT%\Appl\Gipfelglueck
cd %LOCAL_ROOT%\Appl\Gipfelglueck
mkmf
pmake depend
pmake gipfelec.geo
pmake gipfel.geo
```

## Geprüft

FreeGEOS CI-latest (Dezember 2026) unter DOSBox: 1024 x 768 mit 64K Farben,
1280 x 1024 mit 256 Farben, VGA mit 16 Farben. Auf dem Fehlerprüf-Kernel spielten
vier Computer mehrere Minuten lang gegeneinander. `tools/pruefe_regel.c` lässt
die Computergegner auf dem PC ganze Spiele austragen und zählt dabei die Karten
nach.

## Änderungen

- 1.1.1: Echte Hilfe (GIPFELH.000 nach USERDATA\HELP). F1 löst die Hilfe
  nicht mehr selbst aus, sondern reicht die Taste an die Oberfläche
  weiter, die sie über ATTR_GEN_HELP_FILE und ATTR_GEN_HELP_CONTEXT
  „TOC“ öffnet – wie das Fragezeichen.

- 1.1: Spielstand, Statistik und Mitspieler stehen nicht mehr in der `GEOS.INI`, sondern in `USERDATA\GIPFEL.DAT`. Die
  `GEOS.INI` darf höchstens 25 000 Bytes groß werden, sonst startet FreeGEOS nicht.
  Alte Einträge ziehen beim ersten Start von selbst um.

## Version 1.1.2 (28. Dezember 2026)

Info-Fenster ergänzt: „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“. Übrige Info-Inhalte, Logo und ESC/OK unverändert; nur die Patch-Version ist erhöht. Von Johannes bestätigt und hochgeladen.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
