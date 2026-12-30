# Review: fix/handelsbuch-nacharbeit

- **Datum:** 2026-12-30
- **Commit:** a49d4c793ad5aaf9f56ef64adcac36ef1bbf7932 (Basis 7db929d16a2093d1d31ef5ea365e313b74c4c7cc, davor liegt f195cb6)
- **Plan:** docs/plaene/2026-12-30_handelsbuch-nacharbeit.md
- **Urteil:** bestanden
- **Tests:** `python -m pytest <kopie>/tests -c <kopie>/pytest.ini -q -p no:cacheprovider` auf Python 3.14.5 in eigener Kopie: 188 bestanden, 0 Fehler. **Auf Python 3.10 nicht gelaufen.**

## Befunde
Keine Befunde der Schwere hoch oder mittel.

1. **niedrig**, `myfuturetrade/ledger.py:257`: Beim Verkauf wird nur Nettoerlös × Euro-Kurs geprüft, nicht Bruttoerlös × Kurs und Gebühr × Kurs.
   - Nachweis: Verkauf mit Menge `1.` + 969 Nullen + `1`, Preis 2, Gebühr = Menge × 2 − 1, Kurs mit 39 Stellen. Er wird gebucht. Netto × Kurs ist exakt, Brutto × Kurs und Gebühr × Kurs brechen mit `Inexact` ab.
   - Auswirkung: Plan 2 braucht laut Rechenweg alle drei Werte. Nutzt er dafür `exact()`, scheitert er an dieser Buchung, und sie lässt sich nicht korrigieren. Nötig sind Zahlen mit rund 950 Stellen, das entsteht nicht aus echten Handelsdaten.
   - Vorschlag: siehe Befund 2.
2. **niedrig**, `myfuturetrade/ledger.py:257`: Die Regel prüft nur die neue Buchung mit ihrem eigenen Kurs, nicht die FIFO-Teile früherer USDT-Zugänge mit deren Kurs.
   - Nachweis: Start 1000 USDT mit Kurs von 39 Stellen, dann ein Kauf für `1.` + 969 Nullen + `1` USDT mit Kurs 2. Er wird gebucht. FIFO-Teil (971 Stellen) × Startkurs bricht mit `Inexact` ab.
   - Auswirkung: wie Befund 1. Der Plan verlangt nur „USDT-Betrag × Euro-Kurs“ der Buchung, die Umsetzung ist also plantreu.
   - Vorschlag: In Plan 2 entweder zusätzlich die Stellen von Menge, Preis und Gebühr beim Buchen begrenzen (z. B. 50, schließt 1 und 2), oder die Euro-Produkte in `tax.py` mit höherer Genauigkeit als 1000 Stellen rechnen.
3. **niedrig**, `tests/test_ledger.py:287`: Kein Test bemerkt, wenn beim Kauf die falsche Seite geprüft wird.
   - Nachweis: `usdt = booking.inflow` für alle Buchungsarten eingebaut, alle 188 Tests bleiben grün. Im Testfall ist beim Kauf der Preis 1 und die Gebühr 0, Coin-Menge und USDT-Betrag sind also gleich.
   - Auswirkung: Der Code ist heute richtig. Ein späterer Fehler fiele nicht auf.
   - Vorschlag: im Kauffall einen Preis ungleich 1 nehmen, bei dem nur der USDT-Betrag zu lang wird.

## Bewertung der zwei Auslegungen
| Auslegung | Bewertung |
|---|---|
| Die 0 vor dem Komma zählt mit | In Ordnung. „Ausgeschrieben“ enthält diese 0. Kurse unter 1 dürfen damit 49 Nachkommastellen haben. Die Zählung stimmt für 484 Stichproben mit der ausgeschriebenen Zahl überein |
| Verkauf: nur Nettoerlös × Kurs geprüft | Planwortlaut vertretbar. Plan 2 kann nur bei künstlich langen Zahlen scheitern, Schwere **niedrig** (Befunde 1 und 2) |

## Abgleich mit dem Plan
| Abnahmepunkt | Ergebnis |
|---|---|
| Tests auf 3.14 grün, 3.10 offen genannt | erfüllt: 188 grün, 3.10 offen |
| Ohne `exact()` in `allocate()` scheitert Test 1 | erfüllt: 1 Fehler, `test_split_is_exact_beyond_default_precision` |
| Ohne `balances([*earlier, booking])` scheitert Test 2 | erfüllt: 1 Fehler, `test_balance_that_cannot_be_exact_is_rejected` |
| Ohne Kurslängenregel scheitern ihre Tests | erfüllt: 18 Fehler, alle `..._more_than_50_digits_is_rejected` |
| Ohne Euro-Wert-Regel scheitern ihre Tests | erfüllt: 3 Fehler, `test_inexact_euro_value_is_rejected` für start, buy, sell |
| 50 angenommen, 51 und 5000 abgelehnt, Buch unverändert | erfüllt, eigene Probe für start, buy, sell |
| Review wiederholt die Gegenproben | erfüllt |

**Weitere Kursfälle:** `1E+49` und `1E-49` angenommen, `1E+50`, `1E-50`, `1E-999999`, `1E+999999` abgelehnt. Abschließende Nullen zählen mit (`0.9` + 48 Nullen angenommen, + 49 Nullen abgelehnt). NaN, unendlich, 0 und negativ werden wie bisher abgelehnt. Angenommene Kurse kommen unverändert aus der Datei zurück.

**Zusätzliche Gegenproben:** Grenze `>=` statt `>` (12 Fehler), Grenze 51 (18), 0 vor dem Komma nicht gezählt (6), Euro-Produkt ohne `exact()` (3). Überlebt hat nur Befund 3.

**Bestehendes Verhalten:** Der Diff enthält nur Ergänzungen in `ledger.py`, `test_fifo.py` und `test_ledger.py`. `fifo.py` ist unverändert, keine Gegenprobe steckt im Commit. Neu abgelehnt werden nur die im Plan genannten Fälle. Keine Secrets, keine Orders, keine neuen Pakete, keine Schemaänderung.

## Hinweis für `plan` (kein Befund dieses Branches)
Plan 2 verteilt Kosten und Gebühren auf FIFO-Teile. Eine Division wie 1/3 ist nie exakt, dafür kann `exact()` nicht genutzt werden. Die Rundungsregel für diese Teilung sollte im Plan stehen. Der Punkt „Überlanger Euro-Kurs“ unter den Risiken von Plan 2 ist mit dem Merge erledigt.

## Nicht geprüft
- Lauf auf Python 3.10. Nur die Syntax wurde mit Grammatik 3.10 gelesen, das ersetzt keinen Testlauf. Vor dem ersten Deploy nachholen.
