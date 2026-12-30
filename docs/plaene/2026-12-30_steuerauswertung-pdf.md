# Plan 2: Steuerauswertung und PDF-Report

- **Status:** entwurf <!-- entwurf | freigegeben | in_arbeit | im_review | erledigt | verworfen -->
- **Rolle:** umsetzung
- **Branch:** feature/steuerreport
- **Freigabe:** offen <!-- Datum und Wortlaut von Frank -->
- **Grundlage:** [Idee 001](../ideen/001_handelsbuch-steuerreport.md), [Recherche Steuerregeln](../recherche/2026-12-30_steuerregeln-euro-kurs.md), [Recherche PDF-Bibliothek](../recherche/2026-12-30_pdf-bibliothek.md)
- **Startbedingung:** [Plan 1](2026-12-30_handelsbuch-steuerreport.md) ist gemerged (erledigt am 2026-12-30), Frank hat die Annahmen unten bestätigt oder geändert und diesen Plan freigegeben.

## Ziel
Aus dem Handelsbuch entsteht je Steuerjahr ein PDF mit Gewinnen und Verlusten in Euro, getrennt nach Verkäufen innerhalb und nach der Jahresfrist. Der Report zeigt offen, welche Regeln belegt und welche angenommen sind. Er ist keine Steuerberatung.

## Festgelegte Regeln
Stand aller Quellen: 2026-12-30. „BMF“ ist das Schreiben vom 06.03.2025, GZ IV C 1 - S 2256/00042/064/043. Es wurde **nur als Kopie bei Deubner** gelesen. Links stehen im Recherchebericht.

### A. Amtlich belegt
| Punkt | Regel | Quelle |
|---|---|---|
| Jahresfrist | Der Kauftag zählt nicht mit. Innerhalb der Frist bis einschließlich desselben Kalendertags im Folgejahr, ab dem Tag danach außerhalb. 29.02. wird zu 28.02. | § 23 Abs. 1 Satz 1 Nr. 2 EStG, §§ 187 und 188 BGB, § 108 Abs. 1 AO, BMF Rn. 53 |
| Freigrenze | Ab 2024: steuerfrei nur bei einem Gesamtgewinn **unter** 1.000 €, sonst ist alles steuerpflichtig. Es zählen alle privaten Veräußerungsgeschäfte des Jahres. | § 23 Abs. 3 Satz 5 EStG, BMF Rn. 53 |
| FIFO | Zulässig für Frist und Wert, je Wallet und darin je Coin. Die Methode ist zu dokumentieren. | BMF Rn. 61, 62, 103 |
| Gebühren | Kauf: Teil der Anschaffungskosten. Verkauf: Werbungskosten. | BMF Rn. 57, 59, 103 |
| Tausch | Der Tausch eines Kryptowerts in einen anderen ist eine Veräußerung. Für den erhaltenen Wert beginnt die Frist neu. | BMF Rn. 54, 55, 58, 59, BFH IX R 3/22 |
| Euro-Kurs | Marktkurs im Zeitpunkt des Handels, gleichmäßig ermittelt. Kurs und Quelle sind anzugeben. Coinbase ist als Quelle genannt. | BMF Rn. 43, 58, 91, 103 |

### B. Eigene Annahmen, warten auf Frank
Frank hat **noch keine** davon bestätigt.

| Nr. | Annahme | Warum |
|---|---|---|
| 1 | **USDT voll mitrechnen:** Jeder Kauf veräußert USDT, jeder Verkauf schafft einen neuen USDT-Posten. | Folgerung aus BMF Rn. 1 und 54. Das Schreiben nennt USDT nicht. Weglassen könnte das Ergebnis deutlich verfälschen. |
| 2 | **Deutsche Zeit** (`Europe/Berlin`) für Frist und Steuerjahr | Keine amtliche Aussage gefunden. |
| 3 | **Startguthaben gilt als Kauf** zum Euro-Kurs am Starttag, ohne Gebühr. Die Frist beginnt am Starttag. | Für fiktives Guthaben gibt es keine Regel. |
| 4 | **Rundung erst in der Ausgabe**, kaufmännisch auf Cent. Die Freigrenze wird ungerundet geprüft. | Keine amtliche Regel gefunden. |
| 5 | **10.000 USDT Startguthaben** | Reiner Vorschlag. Nötig erst vor der ersten echten Buchung, der Code hängt nicht davon ab. |

### C. Ungeklärt, dafür gilt vorerst ein Rechenweg
| Punkt | Rechenweg in diesem Plan |
|---|---|
| Einordnung von USDT: Denkbar wäre auch eine Kapitalforderung nach § 20 EStG, dann ohne Jahresfrist | wie Annahme 1, Hinweis im Report, USDT wird getrennt ausgewiesen |
| Gebühr beim Tausch gehört zu Veräußerung und Anschaffung zugleich | Kauf: ganz zum gekauften Coin. Verkauf: ganz zum verkauften Coin. Nie doppelt |
| Verteilung der Verkaufsgebühr auf mehrere Käufe | nach Menge |
| Rundung beim Teilen: Eine Teilung wie 1/3 geht nie genau auf | **Vor der Freigabe festzulegen.** Vorschlag: Anteile auf 50 Stellen rechnen, der letzte Teil bekommt den Rest. So stimmt die Summe genau |
| Bewertung streng nach dem Euro-Kurs des Coins | überall USDT-Betrag × Euro-Kurs zu USDT |

### Rechenweg in Euro
Der Euro-Kurs ist immer **Euro je 1 USDT**, so speichert ihn das Handelsbuch (`eur_rate`). Auswertung und Kursabruf nutzen dieselbe Richtung.

| Vorgang | Kosten oder Erlös |
|---|---|
| Kauf, Gebühr in USDT | Kosten des Coins = Erlös der USDT = (Kaufbetrag + Gebühr) × Euro-Kurs |
| Kauf, Gebühr im Coin | Kosten der Nettomenge = Erlös der USDT = Kaufbetrag × Euro-Kurs |
| Verkauf | Erlös des Coins = Verkaufsbetrag brutto × Euro-Kurs. Werbungskosten = Gebühr × Euro-Kurs. Kosten des neuen USDT-Postens = Nettobetrag × Euro-Kurs |
| Startguthaben | Kosten = Menge × Euro-Kurs am Start |

## Umfang
1. **Steuerauswertung** (`tax.py`) je Steuerjahr auf Basis der FIFO-Zuordnung aus Plan 1, für Coins und USDT.
   - Steuerregeln stehen an einer Stelle, mit Quelle. **Die Jahresfrist ist nach Kaufdatum wählbar**, auch „keine Frist, immer steuerpflichtig“. Die Freigrenze ist nach Steuerjahr wählbar.
   - Hinterlegt sind die Jahre 2024 bis 2027, 2027 als „vorläufig“. Für andere Jahre kommt eine klare Meldung statt einer Schätzung.
2. **PDF-Report** (`report.py`) je Steuerjahr:
   - je Teil eines Verkaufs: Coin, Kauf- und Verkaufsdatum, Haltedauer, Menge, Kosten, Erlös, Gebühren, Gewinn
   - zwei Abschnitte (innerhalb und nach der Jahresfrist) mit Summen, Coins und USDT getrennt und zusammen
   - Vergleich des Gesamtgewinns innerhalb der Frist mit der Freigrenze, mit dem Hinweis, dass andere Geschäfte fehlen
   - Seite „Grundlagen“: Rechtsstand, Methode, Kursquellen, Annahmen (B), ungeklärte Punkte (C) und Hinweis auf gewerblichen Handel. Bei mehreren Kursquellen erscheint eine Warnung.
   - auf jeder Seite: „Simulation“ und „Keine Steuerberatung“
3. **Aufruf** auf der Kommandozeile für ein Jahr, dazu ein Beispiel-Report aus festen Testdaten, getrennt vom echten Handelsbuch.
4. **Pakete** in `requirements.txt`: `reportlab==5.1.0`, `pillow==12.3.0`, `tzdata>=2026.2`. Die Installation auf 3.10 und 3.14 ist **noch ungetestet**.
5. **Schrift:** DejaVu Sans 2.37 samt Lizenztext im Projekt, im PDF eingebettet.

## Nicht enthalten
- Berechnung der Steuer selbst, Verlustvortrag und -rücktrag, Daten für die Steuererklärung
- der Reformentwurf (Steuersatz, Pauschbetrag). Vorbereitet ist nur die änderbare Frist
- Auswertung als Gewerbe oder nach § 20 EStG
- Abruf des Euro-Kurses (eigener kleiner Plan)
- Web-Oberfläche, Deploy, Import echter Trades, persönliche Daten im PDF

## Schritte
1. Pakete installieren und ein Test-PDF mit `ÄÖÜäöüß€` auf 3.10 und 3.14 erzeugen. Klappt das nicht, abbrechen und melden. Ausweichlösung laut Recherche ist fpdf2 2.8.9.
2. Lücke in `tests/test_ledger.py` schließen (Review der Nacharbeit, Befund 3): Beim Kauf bemerkt kein Test, wenn die Coin-Menge statt des USDT-Betrags geprüft wird. Kauffall mit einem Preis ungleich 1 ergänzen, bei dem nur der USDT-Betrag zu lang ist.
3. Steuerauswertung mit Tests bauen.
4. PDF-Report und Aufruf mit Tests bauen.
5. Beispiel-Report erzeugen und Frank über `control` zeigen.

## Abnahme
- [ ] `python -m pytest tests` ist auf Python 3.10 und 3.14 grün, das Test-PDF ist auf beiden belegt.
- [ ] **Frist:** Alle vier Beispiele der Recherche stimmen (Kauf 25.07.2023, 28.02.2023, 29.02.2024, 28.02.2027), jeweils letzter Tag innerhalb und erster Tag danach. Geprüft wird die Fristberechnung allein, unabhängig von den hinterlegten Steuerjahren.
- [ ] **Zeit:** Ein Verkauf am 31.12. um 23:30 UTC zählt zum neuen Jahr.
- [ ] **Freigrenze:** 999,99 € liegt darunter, 1.000,00 € nicht. 999,996 € erscheint gerundet als 1.000,00 €, liegt aber darunter.
- [ ] **Änderbare Frist:** Eine Testregel für Käufe ab 01.01.2027 ändert nur diese Käufe, ältere bleiben gleich.
- [ ] **Beträge:** Ein von Hand gerechnetes Beispiel mit Coin- und USDT-Gewinn stimmt auf den Cent. Für jede Zeile im Rechenweg gibt es einen Test.
- [ ] **Keine doppelte Zählung:** Aufgeteilte Kosten und Gebühren ergeben genau den Ausgangsbetrag.
- [ ] **Lange Zahlen:** Die zwei Beispiele aus dem Review (Befunde 1 und 2) brechen nicht mehr unkontrolliert ab: Sie werden ausgewertet oder schon beim Buchen abgelehnt.
- [ ] **Testlücke:** Wird im Handelsbuch beim Kauf die falsche Seite geprüft, scheitert ein Test.
- [ ] **PDF:** Ein mehrseitiger Report trägt beide Vermerke auf jeder Seite, Zeichen stimmen, Summen gleichen der Auswertung. Ein Jahr ohne Verkäufe ergibt einen gültigen Report.
- [ ] Kein `float` bei Geldbeträgen, kein Netzaufruf in Code oder Tests.
- [ ] Frank hat den Beispiel-Report gesehen.

## Abhängigkeiten
| Thema | Zusammenhang |
|---|---|
| Plan 1 | Muss vorher gemerged sein. |
| Euro-Kurs-Abruf | Eigener kleiner Plan. Empfehlung der Recherche: Coinbase `USDT-EUR`, letzte abgeschlossene Minute vor dem Handel, höchstens 60 Minuten alt, nie Quellen mischen. |
| Idee 003 (CoinMarketCap) | Für den Euro-Kurs nicht nötig. |
| [Idee 005](../ideen/005_python-update-lxdms.md) | Neuere reportlab- und Pillow-Versionen brauchen Python 3.11. |

## Risiken und offene Fragen
- **Sehr lange Zahlen:** Bruttobetrag × Kurs, Gebühr × Kurs und FIFO-Teile × Kurs ihres Zugangs können mehr als 1000 Stellen brauchen, obwohl das Handelsbuch die Buchung annimmt. `exact()` bricht dann ab. Das passiert nur bei künstlich langen Zahlen (rund 950 Stellen), siehe [Review](../reviews/2026-12-30_handelsbuch-nacharbeit.md), Befunde 1 und 2. Abhilfe laut Review: Stellen von Menge, Preis und Gebühr beim Buchen begrenzen (z. B. 50) **oder** in `tax.py` mit mehr als 1000 Stellen rechnen. *Empfehlung: das zweite, dann bleibt das Handelsbuch unverändert.*
- **Reform der Jahresfrist:** Ein Referentenentwurf vom 30.09.2026 will die Frist für Käufe **nach dem 31.12.2026** abschaffen. Er ist nicht beschlossen, der Inhalt wurde nur über Fachartikel gelesen. Startet die Simulation 2027, wären alle ihre Käufe betroffen. Rechtsstand Ende Januar 2027 und vor dem ersten Report für 2027 neu prüfen.
- **Gewerblicher Handel:** Häufiges Handeln kann als Gewerbe gelten (BMF Rn. 52). Dann gelten Jahresfrist und Freigrenze nicht, und der Report passt nicht.
- **BMF-Schreiben nur als Kopie gelesen:** Vor dem Merge mit der amtlichen Fassung vergleichen, sobald sie erreichbar ist.
- **Coinbase-Bedingungen nicht vollständig gelesen:** Offen ist vor allem, ob Kurse gespeichert werden dürfen. Vor dem Kurs-Abruf klären.
- **Pillow 12.3.0** hat bekannte Sicherheitslücken, vor allem beim Verarbeiten fremder Dateien. Der Report verarbeitet keine.
- **Server:** Linux-Version, Prozessortyp und Zeitzonendaten auf lxdms sind unbekannt. `frontend` prüft sie vor dem Deploy.

**Fragen an Frank** (vor der Freigabe von Plan 2):
1. USDT voll mitrechnen? *Empfehlung: ja, im Report getrennt ausgewiesen.*
2. Deutsche Zeit für Frist und Steuerjahr? *Empfehlung: ja.*
3. Startguthaben wie ein Kauf zum Euro-Kurs am Starttag behandeln? *Empfehlung: ja.*
4. Erst in der Ausgabe runden? *Empfehlung: ja.* Beim Aufteilen von Kosten bekommt der letzte Teil den winzigen Rest, damit die Summe stimmt.

Vor dem ersten Simulationslauf, nicht für die Freigabe: Startet die Simulation mit 10.000 USDT? *Empfehlung: ja.*
