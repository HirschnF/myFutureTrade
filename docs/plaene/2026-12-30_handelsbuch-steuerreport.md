# Plan: Handelsbuch und Steuerreport

- **Status:** entwurf <!-- entwurf | freigegeben | in_arbeit | im_review | erledigt | verworfen -->
- **Rolle:** umsetzung
- **Branch:** feature/handelsbuch-steuerreport
- **Freigabe:** offen <!-- Datum und Wortlaut von Frank -->
- **Grundlage:** [Idee 001](../ideen/001_handelsbuch-steuerreport.md)
- **Startbedingung:** Schritt 0 ist erledigt, seine Ergebnisse stehen in diesem Plan, und Frank hat freigegeben.

## Ziel
Jeder simulierte Kauf und Verkauf steht dauerhaft und unverändert in einem Handelsbuch. Daraus entsteht je Steuerjahr ein PDF, das Gewinne und Verluste in Euro zeigt, getrennt nach Verkäufen innerhalb und nach der Jahresfrist.

## Umfang
1. **Handelsbuch** in einer SQLite-Datei (`data/handelsbuch.sqlite3`, liegt nicht im Git, Pfad einstellbar).
   - Buchungsarten: Startguthaben, Kauf, Verkauf.
   - Je Buchung: laufende Nummer, Zeitpunkt (UTC), Handelspaar, Menge, Preis in USDT, Gebühr mit Währung, Euro-Kurs mit Quelle und Zeitpunkt des Kurses.
   - Beträge werden als Text gespeichert und mit `Decimal` gerechnet.
   - Die Datenbank selbst verhindert Ändern und Löschen von Buchungen.
   - Abgelehnt werden: Verkauf über Bestand, Kauf über USDT-Guthaben, Menge oder Preis null oder negativ, Zeit ohne Zeitzone, fehlender Euro-Kurs, Zeitpunkt vor der letzten Buchung.
2. **FIFO-Zuordnung:** Ein Verkauf verbraucht die ältesten Käufe desselben Coins zuerst, auch in Teilmengen. Sie wird bei jedem Report aus dem Buch berechnet und nicht gespeichert.
3. **Steuerauswertung** je Steuerjahr nach den Regeln aus Schritt 0.
4. **PDF-Report** je Steuerjahr: je zugeordnetem Teil eines Verkaufs Kauf- und Verkaufsdatum, Haltedauer, Menge, Kosten, Erlös, Gebühren, Gewinn in Euro. Zwei getrennte Abschnitte (innerhalb und nach der Jahresfrist) mit Summen, dazu Kursquellen und Rechtsstand. Auf jeder Seite: „Simulation“ und „Keine Steuerberatung“.
5. **Aufruf** auf der Kommandozeile: Report für ein Jahr erzeugen, dazu ein Beispiel-Report aus festen Testdaten in einer eigenen Datei, getrennt vom echten Handelsbuch.

## Nicht enthalten
- Live-Kurse, MEXC-Anbindung und Coin-Auswahl (Idee 002)
- automatischer Abruf des Euro-Kurses: Das Handelsbuch bekommt Kurs und Quelle übergeben
- Handelsstrategie und automatisches Auslösen von Käufen und Verkäufen
- Web-Oberfläche und Download-Knopf (`frontend`, eigener Plan), Deploy (Idee 004)
- CSV-Import echter Trades, Daten für die Steuererklärung, persönliche Daten im PDF
- Staking, Airdrops, Ein- und Auszahlungen von Coins
- Korrektur falscher Buchungen. Bei Bedarf später als Gegenbuchung in einem eigenen Plan

## Schritte
### Schritt 0: Recherche (`recherche`, vor der Freigabe, ohne Code)
Berichte nach `docs/recherche/`. `plan` trägt die Ergebnisse danach unter „Festgelegte Regeln“ ein.

**A. Steuerregeln, mit amtlicher Quelle (Gesetzestext, BMF-Schreiben) und Gültigkeitsdatum:**
1. § 23 EStG: Wie wird die Jahresfrist genau berechnet (erster und letzter Tag, Schaltjahr)? Zählt deutsche Zeit oder UTC, auch für das Steuerjahr?
2. Welche Freigrenze gilt für welches Jahr, und wie wirkt sie?
3. Ist FIFO zulässig, und wird je Coin oder je Wallet gerechnet?
4. Wie werden Gebühren beim Kauf und beim Verkauf behandelt, auch wenn sie in einem Coin bezahlt werden?
5. **Ist der Tausch USDT gegen Coin selbst eine Veräußerung von USDT?** Das entscheidet, ob auch USDT-Bestände nach FIFO geführt werden und wie das Startguthaben bewertet wird.
6. Welcher Euro-Kurs ist erlaubt (Zeitpunkt, Tageskurs, Quelle)? Wie wird gerundet?

**B. Euro-Kurs zu USDT:** eine kostenlose Quelle mit Verlauf und erlaubter Nutzung, die zu A6 passt.

**C. PDF-Bibliothek:** läuft auf Python 3.10 und 3.14, unter Windows und Linux, freie Lizenz, Umlaute und Euro-Zeichen, Tabellen über mehrere Seiten. Auch prüfen, ob `tzdata` für Zeitzonen unter Windows nötig ist.

### Festgelegte Regeln
Wird aus Schritt 0 gefüllt. Teil C (Pakete) liegt vor, A und B sind offen. Ohne Eintrag wird nichts davon gebaut.

| Punkt | Regel | Quelle und Stand |
|---|---|---|
| Jahresfrist und Zeitzone | offen | – |
| Freigrenze je Jahr | offen | – |
| FIFO-Bezug | offen | – |
| Gebühren | offen | – |
| USDT-Tausch und Startguthaben | offen | – |
| Euro-Kurs und Rundung | offen | – |
| Pakete mit Version | `reportlab==5.1.0`, `pillow==12.3.0`, `tzdata>=2026.2`. **Installation auf 3.10 und 3.14 noch ungetestet.** | [Recherche PDF-Bibliothek](../recherche/2026-12-30_pdf-bibliothek.md), 2026-12-30 |

### Umsetzung (`umsetzung`, nach der Freigabe)
1. Paket `myfuturetrade/` mit dem Handelsbuch anlegen (`ledger.py`), mit Tests.
2. FIFO-Zuordnung bauen (`fifo.py`), mit Tests.
3. Steuerauswertung bauen (`tax.py`). Jahresabhängige Werte stehen an einer Stelle, mit Quelle im Kommentar. Fehlt ein Jahr, kommt eine klare Meldung statt einer Schätzung.
4. PDF-Report und Aufruf bauen (`report.py`), festgelegte Pakete in `requirements.txt` eintragen.
5. Beispiel-Report erzeugen und Frank über `control` zeigen.

## Abnahme
- [ ] `python -m pytest tests` ist auf Python 3.14 grün. Der Lauf auf 3.10 ist belegt, sonst steht er offen im Abschlussbericht.
- [ ] **Buch:** Eine gespeicherte Buchung kommt mit exakt gleichen Beträgen zurück. Ändern und Löschen scheitern auch per direktem SQL.
- [ ] **Buch:** Für jede Ablehnung aus dem Umfang gibt es einen Test, und danach ist das Buch unverändert.
- [ ] **FIFO:** Tests für Teilverkauf, einen Verkauf über mehrere Käufe, mehrere Coins und Restbestand. Die zugeordneten Mengen ergeben genau die Verkaufsmenge.
- [ ] **Frist:** Tests für den letzten Tag innerhalb und den ersten Tag nach der Frist, Schaltjahr, Jahreswechsel und einen Verkauf mit Teilen in beiden Abschnitten.
- [ ] **Steuer:** Für jede festgelegte Regel gibt es mindestens einen Test. Ein von Hand gerechnetes Beispiel in Euro stimmt auf den Cent.
- [ ] **PDF:** Ein mehrseitiger Report trägt beide Vermerke auf jeder Seite, Umlaute und Euro-Zeichen stimmen, und die Summen gleichen der Auswertung. Ein Jahr ohne Verkäufe ergibt einen gültigen Report.
- [ ] Kein `float` bei Geldbeträgen, kein Netzaufruf in Code oder Tests.
- [ ] Frank hat den Beispiel-Report gesehen.

## Abhängigkeiten
| Thema | Zusammenhang |
|---|---|
| Idee 002 (MEXC) | Liefert später Preise und Gebühren. Dieser Plan braucht sie nicht, er arbeitet mit Testdaten. |
| Euro-Kurs | Quelle klärt Schritt 0. Der automatische Abruf braucht einen eigenen kleinen Plan, vor dem ersten laufenden Simulationshandel. |
| Idee 003 (CoinMarketCap) | Nur nötig, falls Schritt 0 sie als Euro-Kursquelle empfiehlt. |
| Idee 004 (lxdms) | Das Backup muss `data/handelsbuch.sqlite3` enthalten. |

## Risiken und offene Fragen
- **USDT-Tausch:** Gilt er als Veräußerung, wird die Auswertung deutlich größer. Dann teilt `plan` sie vor der Freigabe in einen zweiten Plan auf.
- **Pakete:** Die Auswahl beruht nur auf Doku und Paketangaben. `umsetzung` testet zuerst die Installation und ein PDF mit `ÄÖÜäöüß€` auf 3.10 und 3.14. Klappt das nicht, bricht sie ab und meldet es. Ausweichlösung laut Recherche ist fpdf2 2.8.9.
- **Pillow 12.3.0** hat bekannte Sicherheitslücken, vor allem beim Verarbeiten fremder Dateien. Der Report verarbeitet keine fremden Bilder oder PDFs. Neuere Versionen brauchen Python 3.11, siehe [Idee 005](../ideen/005_python-update-lxdms.md).
- **Schrift:** Die Recherche empfiehlt, DejaVu Sans samt Lizenztext ins Projekt zu legen und einzubetten. Ob das Euro-Zeichen stimmt, zeigt erst das Test-PDF.
- **Server:** Linux-Version, Prozessortyp und Zeitzonendaten auf lxdms sind unbekannt. `frontend` prüft sie vor dem Deploy.
- **Rechtsstand:** Regeln können sich ändern. Der Report nennt deshalb den Stand der Regeln.
- **Vollständigkeit:** Der Report kennt nur die Simulation. Echte Trades von Frank fehlen, etwa für die Freigrenze.

**Fragen an Frank:**
1. Gibst du den Plan frei? *Empfehlung: erst, wenn die Steuerregeln aus Schritt 0 eingetragen sind.*
2. Mit wie viel USDT startet die Simulation? *Empfehlung: 10.000 USDT, einstellbar vor der ersten Buchung.*
