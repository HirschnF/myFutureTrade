# Plan: Nacharbeit am Handelsbuch

- **Status:** freigegeben <!-- entwurf | freigegeben | in_arbeit | im_review | erledigt | verworfen -->
- **Rolle:** umsetzung
- **Branch:** fix/handelsbuch-nacharbeit
- **Freigabe:** 2026-12-30, Frank: „Ja, Plan freigeben“ (über `control`, gilt nur für diesen Plan) <!-- Datum und Wortlaut von Frank -->
- **Grundlage:** [Idee 006](../ideen/006_nacharbeit-handelsbuch.md), [Review](../reviews/2026-12-30_handelsbuch.md), Befunde 1 bis 3

## Ziel
Fehler beim exakten Rechnen fallen in den Tests sofort auf. Ein unbrauchbar langer Euro-Kurs kommt gar nicht erst ins Handelsbuch, denn Buchungen lassen sich nicht korrigieren.

## Umfang
1. **Test FIFO ohne Runden** (`tests/test_fifo.py`): zwei Käufe zu je `1.0000000000000000000000000000000000001`, Verkäufe `0.3` und `1.7`, fest erwartete Teilmengen.
2. **Test für den Bestand** (`tests/test_ledger.py`): Startguthaben `1E+990`, dann ein Kauf von `1E-20`. Er wird abgelehnt, das Buch bleibt unverändert.
3. **Euro-Kurs begrenzen** (`myfuturetrade/ledger.py`), für alle drei Buchungsarten. Abgelehnt wird:
   - ein Kurs, der ausgeschrieben mehr als 50 Stellen hat, vor und nach dem Komma zusammengezählt
   - eine Buchung, deren USDT-Betrag × Euro-Kurs nicht exakt berechenbar ist

## Nicht enthalten
- Geschwindigkeit bei langen Büchern (Befund 4), erst bei Bedarf
- Steuerauswertung, neue Pakete, Änderungen am Datenbankschema

## Schritte
1. Tests 1 und 2 schreiben. Sie sind mit dem heutigen Code grün.
2. Tests für die Kursgrenze schreiben, dann die Prüfung einbauen.
3. Gegenprobe: jeden Fehler unten kurz einbauen, den passenden Test scheitern sehen, Änderung zurücknehmen. Ergebnis im Abschlussbericht nennen.

## Abnahme
- [ ] `python -m pytest tests` ist auf Python 3.14 grün. Der Lauf auf 3.10 bleibt offen, wie in Plan 1 vermerkt.
- [ ] Ohne `exact()` in `allocate()` (`fifo.py`) scheitert Test 1.
- [ ] Ohne die Zeile `balances([*earlier, booking])` in `_check_amounts()` (`ledger.py`) scheitert Test 2.
- [ ] Ohne die neue Kursprüfung scheitern ihre Tests, jede der beiden Regeln einzeln.
- [ ] Ein Kurs mit 50 Stellen wird angenommen, mit 51 und mit 5000 abgelehnt. Das Buch bleibt bei jeder Ablehnung unverändert.
- [ ] Das Review wiederholt die Gegenproben selbst.

## Risiken und offene Fragen
- 50 Stellen sind eine eigene Festlegung. Echte Kurse sind viel kürzer.

**Frage an Frank, beantwortet am 2026-12-30:** „Gibst du den Plan ‚Nacharbeit am Handelsbuch‘ zur Umsetzung frei?“ Antwort: „Ja, Plan freigeben“.
