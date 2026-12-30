# Plan 1: Handelsbuch und FIFO

- **Status:** erledigt <!-- entwurf | freigegeben | in_arbeit | im_review | erledigt | verworfen -->
- **Rolle:** umsetzung
- **Branch:** feature/handelsbuch
- **Freigabe:** 2026-12-30, Frank: „Ja, Plan 1 freigeben“ (über `control`, gilt nur für Plan 1) <!-- Datum und Wortlaut von Frank -->
- **Ergebnis:** gemerged am 2026-12-30 als v0.2.0 (`10acb96`), [Review](../reviews/2026-12-30_handelsbuch.md) bestanden. **Offen:** Testlauf auf Python 3.10
- **Grundlage:** [Idee 001](../ideen/001_handelsbuch-steuerreport.md), [Recherche Steuerregeln](../recherche/2026-12-30_steuerregeln-euro-kurs.md)
- **Danach:** [Plan 2: Steuerauswertung und PDF-Report](2026-12-30_steuerauswertung-pdf.md)

**Warum zwei Pläne:** Die Recherche ergab, dass ein Coin-Kauf nach der BMF-Linie auch USDT veräußert. Damit wird die Auswertung zu groß für einen Branch. Der Schnitt liegt zwischen Mengen und Steuern: Plan 1 hält fest, was passiert ist und welche Menge aus welchem Zugang stammt. Plan 2 bewertet das in Euro. Plan 1 ist deshalb richtig, egal wie die offenen Steuerfragen ausgehen.

## Ziel
Jeder simulierte Kauf und Verkauf steht dauerhaft und unverändert in einem Handelsbuch. Für jede abgegebene Menge ist nachvollziehbar, aus welchem Zugang sie stammt, bei Coins und bei USDT.

## Umfang
1. **Handelsbuch** in einer SQLite-Datei (`data/handelsbuch.sqlite3`, nicht im Git, Pfad einstellbar). Ein Buch steht für genau ein simuliertes MEXC-Konto.
   - Buchungsarten: Startguthaben (genau einmal, als erste Buchung), Kauf, Verkauf.
   - Je Buchung: laufende Nummer, Zeitpunkt (UTC), Handelspaar, Menge, Preis in USDT, Gebühr mit Währung, Euro-Kurs zu USDT mit Quelle und Kurszeit. Beim Startguthaben entfallen Handelspaar, Preis und Gebühr.
   - Die Höhe des Startguthabens wird übergeben. Es gibt keinen eingebauten Standardwert.
   - Beträge werden als Text gespeichert und mit `Decimal` exakt gerechnet, ohne Runden.
2. **Schutz:** Die Datenbank selbst verhindert Ändern, Löschen und Überschreiben von Buchungen. Prüfen und Speichern laufen in einer Transaktion.
3. **Bestände** je Coin und für USDT, berechnet aus dem Buch.
4. **FIFO-Zuordnung** je Coin und genauso für USDT. Sie wird aus dem Buch berechnet und nicht gespeichert. Ergebnis je Teil: Abgang, zugehöriger Zugang, Menge. Reihenfolge ist die laufende Nummer.

| Buchung | Zugang | Abgang |
|---|---|---|
| Startguthaben | USDT | – |
| Kauf, Gebühr in USDT | Coin: Menge | USDT: Kaufbetrag + Gebühr |
| Kauf, Gebühr im gekauften Coin | Coin: Menge − Gebühr | USDT: Kaufbetrag |
| Verkauf, Gebühr in USDT | USDT: Verkaufsbetrag − Gebühr | Coin: Menge |

**Abgelehnt werden:**
- Verkauf über den Coin-Bestand, Kauf über das USDT-Guthaben
- Menge, Preis oder Euro-Kurs null oder negativ, negative Gebühr (0 ist erlaubt)
- Gebühr, die den ganzen Zugang aufbraucht
- Gebühr in einem dritten Coin (etwa MX), beim Verkauf jede Gebühr außer in USDT
- Zeit ohne Zeitzone, Zeitpunkt vor der letzten Buchung
- fehlender Euro-Kurs, fehlende Quelle oder Kurszeit, Kurszeit nach dem Handelszeitpunkt
- `float` als Betrag

## Nicht enthalten
- Euro-Gewinne, Jahresfrist, Freigrenze, Steuerjahr und PDF (Plan 2)
- automatischer Abruf des Euro-Kurses: Das Buch bekommt Kurs, Quelle und Kurszeit übergeben
- Live-Kurse, MEXC-Anbindung und Coin-Auswahl (Idee 002), Handelsstrategie
- Web-Oberfläche und Deploy
- mehrere Konten, Ein- und Auszahlungen, Staking, Import echter Trades
- Korrektur falscher Buchungen, bei Bedarf später als Gegenbuchung in einem eigenen Plan

## Schritte
1. Paket `myfuturetrade/` mit dem Handelsbuch anlegen (`ledger.py`), mit Tests. Nur Standardbibliothek, keine neuen Pakete.
2. FIFO-Zuordnung für Coins und USDT bauen (`fifo.py`), mit Tests.
3. Durchgerechnetes Beispiel als Test: Startguthaben, zwei Käufe, ein Teilverkauf und ein weiterer Kauf, der USDT aus zwei Zugängen verbraucht.

## Abnahme
- [x] `python -m pytest tests` ist auf Python 3.14 grün. Der Lauf auf 3.10 ist belegt, sonst steht er offen im Abschlussbericht. Ergebnis: 3.14 grün, 150 Tests.
- [ ] **Noch offen:** Testlauf auf Python 3.10. Er muss vor dem ersten Deploy laufen.
- [x] Eine gespeicherte Buchung kommt mit exakt gleichen Werten zurück, auch bei vielen Nachkommastellen.
- [x] `UPDATE`, `DELETE` und `INSERT OR REPLACE` auf vorhandene Buchungen scheitern auch per direktem SQL.
- [x] Für jede Ablehnung gibt es einen Test, und danach ist das Buch unverändert.
- [x] Zwei gleichzeitige Käufe können das Guthaben nicht überziehen.
- [x] FIFO: Tests für Teilverkauf, Verkauf über mehrere Käufe, mehrere Coins, gleiche Zeitpunkte und alle Zeilen der Tabelle oben.
- [x] Die zugeordneten Mengen ergeben genau die Abgangsmenge. Zugänge minus Abgänge ergeben genau den Bestand, auch bei USDT.
- [x] Kein `float` bei Geldbeträgen, kein Netzaufruf in Code oder Tests.

## Abhängigkeiten
| Thema | Zusammenhang |
|---|---|
| Plan 2 | Baut auf Buch und FIFO auf. |
| Euro-Kurs-Abruf | Eigener kleiner Plan, nötig vor dem ersten laufenden Simulationshandel. Plan 1 arbeitet mit Testdaten. |
| Idee 002 (MEXC) | Liefert später Preise und Gebühren. Dort klären, in welcher Währung MEXC Gebühren abzieht. |
| Idee 004 (lxdms) | Das Backup muss `data/handelsbuch.sqlite3` enthalten. |

## Risiken und offene Fragen
- **FIFO je Konto und Coin** ist nach BMF Rn. 61 und 62 zulässig. Gelesen wurde das Schreiben nur als Kopie bei Deubner, die amtliche Seite war nicht erreichbar.
- **USDT-Zugänge** werden immer mitgeführt, das legt steuerlich nichts fest. Ob sie in die Auswertung zählen, entscheidet Plan 2.
- **Schutz hat Grenzen:** Wer die Datei löscht oder den Schutz in der Datenbank entfernt, kommt daran vorbei. Dagegen hilft nur das Backup.
- **Nur `Ledger` schreibt in die Datei.** Die fachlichen Prüfungen liegen im Python-Code. Eine falsche Buchung per direktem SQL überzieht das Konto oder macht das Buch unlesbar, dann hilft nur das Backup.
- **Nacharbeit** aus dem Review: [Idee 006](../ideen/006_nacharbeit-handelsbuch.md).
- **Python 3.10** ist auf Franks PC über den Python-Launcher nicht zu finden. Ein Weg für den Test auf 3.10 fehlt noch.

**Frage an Frank, beantwortet am 2026-12-30:** „Gibst du Plan 1 ‚Handelsbuch und FIFO‘ zur Umsetzung frei?“ Antwort: „Ja, Plan 1 freigeben“. Steuerfragen und die Höhe des Startguthabens bleiben offen, Plan 1 braucht sie nicht.
