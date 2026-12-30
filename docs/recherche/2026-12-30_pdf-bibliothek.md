# Recherche: Welche PDF-Bibliothek läuft auf Python 3.10 und 3.14?

- **Abgerufen:** 2026-12-30 (gilt für alle Links, Uhrzeit nicht erfasst)
- **Auftrag:** Schritt 0, Teil C aus dem [Plan Handelsbuch und Steuerreport](../plaene/2026-12-30_handelsbuch-steuerreport.md)
- **Art der Prüfung:** nur Doku und Paketangaben gelesen. Nichts installiert, kein Test-PDF erzeugt.

## Kurzantwort
**Empfehlung: `reportlab==5.1.0` mit `pillow==12.3.0`, dazu `tzdata`.**

- **Nicht die neueste Version nehmen:** reportlab 5.2.0 nennt zwar Python 3.10, verlangt aber Pillow ab 13.0.0, und das gibt es erst ab Python 3.11. Laut diesen Angaben ist 5.2.0 auf dem Server mit Python 3.10 nicht installierbar.
- **5.1.0 ist die neueste passende Version.** Alle späteren (5.1.1, 5.1.2, 5.1.3, 5.2.0) verlangen Pillow 13.
- **Python 3.10 ist seit Oktober 2026 abgekündigt.** Auch fpdf2, Pillow und fonttools haben es fallen gelassen. Die Empfehlung ist deshalb eine Übergangslösung, bis der Server ein neueres Python hat.
- **`tzdata` ist unter Windows nötig** und auf Linux eine sinnvolle Absicherung.

## Belege

### Vergleich
| | reportlab | fpdf2 | WeasyPrint |
|---|---|---|---|
| Neueste Version | [5.2.0](https://pypi.org/project/reportlab/), 2026-12-22 | [2.9.0](https://pypi.org/project/fpdf2/), 2026-10-29 | [70.0](https://pypi.org/project/weasyprint/), 2026-09-08 |
| Python laut Paket | ab 3.10, praktisch ab 3.11 (wegen Pillow 13) | ab 3.11 | ab 3.10 |
| **Neueste Version für 3.10 und 3.14** | **[5.1.0](https://pypi.org/pypi/reportlab/5.1.0/json), 2026-10-22** | **[2.8.9](https://pypi.org/pypi/fpdf2/2.8.9/json), 2026-09-29** | 70.0 laut eigener Angabe, Abhängigkeiten nicht ganz geprüft |
| Lizenz | BSD | LGPL-3.0-only | BSD |
| Pflichtpakete der passenden Version | pillow ab 9.0.0, charset-normalizer | pillow ab 8.3.2 (nicht 9.2), fonttools ab 4.34.0, defusedxml | [8 Pakete](https://pypi.org/pypi/weasyprint/json), u. a. cffi, pydyf, fonttools, Pillow |
| Systempakete | in den Paketangaben keine genannt | in den Paketangaben keine genannt | [Pango nötig](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html), unter Windows über MSYS2 |
| Tabellen über Seiten | ja, [`repeatRows`](https://docs.reportlab.com/reportlab/userguide/ch7_tables/) wiederholt Kopfzeilen | ja, [Kopfzeilen wiederholen sich automatisch](https://py-pdf.github.io/fpdf2/Tables.html) | nicht geprüft |
| Vermerk auf jeder Seite | ja, [`onFirstPage` und `onLaterPages`](https://docs.reportlab.com/reportlab/userguide/ch5_platypus/) | ja, [`header()` und `footer()`](https://py-pdf.github.io/fpdf2/fpdf/fpdf.html) | nicht geprüft |

5.1.0 und 2.8.9 führen Python 3.10 und 3.14 ausdrücklich auf und sind nicht zurückgezogen. PyPI nennt für beide keine bekannten Sicherheitslücken.

### Warum reportlab
- Es erfüllt alle Anforderungen laut Doku und braucht weniger Pakete als fpdf2.
- Die BSD-Lizenz hat weniger Auflagen als die LGPL. Für den eigenen Gebrauch wäre auch die LGPL kein erkennbares Hindernis (Einschätzung, keine Rechtsberatung).
- fpdf2 2.8.9 ist die gute **Ausweichlösung**. Dort muss auch fonttools begrenzt werden: [Ab 4.66.0 fehlt Python 3.10](https://raw.githubusercontent.com/fonttools/fonttools/main/NEWS.rst), die letzte Version davor ist 4.65.0 (2026-09-10).
- WeasyPrint scheidet wegen der Systempakete aus.

### Pillow: der Haken
- [Pillow 13.0.0](https://pypi.org/project/pillow/) (2026-10-16) verlangt Python ab 3.11. Laut [Pillow-Tabelle](https://pillow.readthedocs.io/en/stable/installation/python-support.html) deckt nur die Reihe 12 sowohl 3.10 als auch 3.14 ab.
- [Pillow 12.3.0](https://pypi.org/pypi/pillow/12.3.0/json) (2026-07-01, Lizenz MIT-CMU) ist die [letzte Version der Reihe 12](https://pillow.readthedocs.io/en/stable/releasenotes/index.html). Fertige Pakete gibt es für Python 3.10 (Linux x86_64) und 3.14 (Windows 64 Bit).
- **Sicherheit:** Pillow 13.0.0 schließt [mehrere Lücken](https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html), zwei davon kritisch. PyPI führt für 12.3.0 mindestens zwei offene Lücken. Die Beschreibungen betreffen vor allem das Verarbeiten fremder oder manipulierter Bild- und PDF-Dateien. Unser Report soll nur eigene Texte und Zahlen ausgeben, das Risiko schätze ich deshalb als gering ein.

### Schriftarten
- **Eingebaute Schriften reichen voraussichtlich:** reportlab nutzt für sie standardmäßig [WinAnsi, also Codepage 1252](https://docs.reportlab.com/reportlab/userguide/ch3_fonts/). Die [Zeichentabelle](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1252.TXT) enthält €, Ä, Ö, Ü, ß, ä, ö und ü. Diese Schriften werden aber nicht ins PDF eingebettet.
- **Besser: DejaVu Sans als TTF einbetten.** Dann sind auch andere Zeichen möglich, und die Darstellung hängt nicht vom PDF-Programm ab. DejaVu Sans deckt [alle Zeichen des Latin-1-Blocks und 26 von 31 Währungszeichen](https://raw.githubusercontent.com/dejavu-fonts/dejavu-fonts/master/unicover.txt) ab. Dass € darunter ist, steht dort nicht einzeln.
- Neueste Version ist [2.37](https://dejavu-fonts.github.io/) (2016-07-30). Die [Lizenz](https://dejavu-fonts.github.io/License.html) erlaubt die Weitergabe, der Lizenztext muss mit ins Projekt.
- Die Schriftdateien gehören ins Projekt. Auf Systemschriften nicht verlassen, sie unterscheiden sich zwischen Windows und Linux.
- reportlab bringt vermutlich die Schrift Vera mit. Belegt ist das nur für den [Quellcode 4.4.9 bei Debian](https://sources.debian.org/data/main/p/python-reportlab/4.4.9-1/src/reportlab/fonts), nicht für 5.1.0.

### Zeitzonen und tzdata
- **Windows:** Die [Python-Doku](https://docs.python.org/3/library/zoneinfo.html) (Stand 3.15.3, gleich in [3.10](https://docs.python.org/3.10/library/zoneinfo.html)) sagt, dass Windows keine Zeitzonen-Datenbank hat, und empfiehlt `tzdata` als Abhängigkeit. Fehlt beides, bricht `ZoneInfo("Europe/Berlin")` mit `ZoneInfoNotFoundError` ab.
- **Linux:** Python nimmt zuerst die Daten des Systems und fällt sonst auf `tzdata` zurück. Ist das Systempaket vorhanden, geht es ohne. Ob es auf lxdms installiert ist, wurde nicht geprüft.
- **Paket:** [tzdata 2026.6](https://pypi.org/pypi/tzdata/json) (2026-10-28), Apache-2.0, ohne Abhängigkeiten, Python ab 2.
- Auf Franks PC ist tzdata 2026.2 schon vorhanden, vermutlich durch ein anderes Paket. Es gehört trotzdem in `requirements.txt`.

### Python 3.10
Der Support endete laut [Python-Übersicht](https://devguide.python.org/versions/) am 2026-10-01. Es gibt keine Sicherheitsupdates mehr vom Python-Projekt. Ob die Linux-Distribution des Servers noch eigene liefert, ist offen.

## Unsicher oder widersprüchlich
- **Installation nicht getestet.** Dass die Kombination auf beiden Versionen läuft, folgt nur aus den Paketangaben.
- **Widerspruch bei reportlab:** 5.1.1 bis 5.2.0 geben Python 3.10 an, obwohl ihr Pflichtpaket es ausschließt.
- **Server:** Linux-Version, Prozessortyp und tzdata sind unbekannt. Das Pillow-Paket für Linux x86_64 braucht glibc ab 2.27 oder 2.28 (aus dem Dateinamen abgelesen).
- **Euro-Zeichen und Umlaute:** aus Doku und Zeichentabellen abgeleitet, nicht an einem PDF gesehen.
- **WeasyPrint auf 3.10:** Das neueste [pydyf 0.13.0](https://pypi.org/pypi/pydyf/json) verlangt Python 3.11. Ob eine ältere Version genügt, wurde nicht weiter verfolgt.
- **Pillow-Lücken:** Die Liste bei PyPI war nur teilweise lesbar, es können mehr als zwei sein.

## Vorschlag für das Projekt
Für „Pakete mit Version“ im Plan und für `requirements.txt`:

```text
reportlab==5.1.0
pillow==12.3.0
tzdata>=2026.2
```

- **`charset-normalizer` nicht festschreiben:** Es kommt automatisch mit. reportlab verlangt keine bestimmte Version, und auf Franks PC ist 3.4.7 schon installiert.
- **Globale Umgebung:** Auf dem PC teilen sich alle Projekte dieselben Pakete. In der Paketliste vom 2026-12-30 standen weder reportlab noch Pillow, ein Versionskonflikt ist dort also nicht zu sehen.
- **Tests:** Ein mehrseitiges PDF mit `ÄÖÜäöüß€` auf beiden Python-Versionen, dazu ein Test für `ZoneInfo("Europe/Berlin")`.
- **Vor dem Deploy:** `frontend` prüft auf lxdms Linux-Version, Prozessortyp und Zeitzonendaten.
- **Später:** Sobald der Server Python 3.11 oder neuer hat, auf aktuelles reportlab und Pillow ab 13 wechseln.

Auffälligkeiten: In den gelesenen Auszügen sind keine Anweisungen an Agents aufgefallen.
