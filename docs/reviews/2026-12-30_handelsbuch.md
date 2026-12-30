# Review: feature/handelsbuch

- **Datum:** 2026-12-30
- **Commit:** 8e5ca1be5f55b9bdaaa591a3d83ff87e2364c1cc (Basis b5e74cc)
- **Plan:** docs/plaene/2026-12-30_handelsbuch-steuerreport.md
- **Urteil:** bestanden
- **Tests:** `python -m pytest <kopie>/tests -c <kopie>/pytest.ini` auf Python 3.14 in eigener Kopie: 150 bestanden, 0 Fehler. Davon gehören 112 zu Handelsbuch und FIFO. **Auf Python 3.10 nicht gelaufen.**

## Befunde
Keine Befunde der Schwere hoch oder mittel.

1. **niedrig**, `tests/test_fifo.py:112`: Kein Test bemerkt, wenn FIFO still rundet.
   - Nachweis: Ohne `exact()` in `fifo.py:27` bleiben alle 112 Tests grün. Bei Mengen mit 37 Nachkommastellen wird die Aufteilung auf die Käufe dann falsch, obwohl die Summe des Abgangs noch stimmt.
   - Auswirkung: Der Code rechnet heute richtig. Ein späterer Fehler an dieser Stelle fiele nicht auf.
   - Vorschlag: Test mit zwei Käufen zu je `1.0000000000000000000000000000000000001`, Verkäufen `0.3` und `1.7` und fest erwarteten Teilmengen.
2. **niedrig**, `ledger.py:244`: Auch die Prüfung, ob der neue Bestand exakt darstellbar ist, hat keinen eigenen Test.
   - Nachweis: Ohne die Zeile bleiben alle Tests grün. Startguthaben `1E+990` und Kauf von `1E-20` würden dann gespeichert, danach scheitert jede Bestandsabfrage. Der echte Code lehnt den Kauf richtig ab.
   - Vorschlag: diesen Fall als Test aufnehmen.
3. **niedrig**, `ledger.py:193`: Die Grenze von 1000 Stellen gilt nicht für den Euro-Kurs.
   - Nachweis: Ein Kurs mit 5000 Stellen wird gespeichert. Menge × Kurs mit `exact()` bricht danach mit `Inexact` ab.
   - Auswirkung: Plan 2 könnte so eine Buchung nicht auswerten, und sie lässt sich nicht korrigieren. Mit echten Kursen ist das unwahrscheinlich.
   - Vorschlag: Stellenzahl des Kurses beim Buchen begrenzen, spätestens mit Plan 2.
4. **niedrig**, `ledger.py:201`: Jede Buchung liest und rechnet das ganze Buch neu, während die Schreibsperre gehalten wird.
   - Nachweis: Bei 1000 Buchungen dauert eine weitere rund 0,05 Sekunden, der Aufwand wächst mit der Länge des Buchs.
   - Vorschlag: Für Plan 1 in Ordnung. Vor einer Strategie mit sehr vielen Trades neu messen.

## Abgleich mit dem Plan
| Abnahmepunkt | Ergebnis |
|---|---|
| Tests auf 3.14 grün, 3.10 belegt oder offen genannt | erfüllt, 3.10 ist offen |
| Werte kommen exakt zurück | erfüllt, auch Nullen am Ende bleiben erhalten |
| `UPDATE`, `DELETE`, `INSERT OR REPLACE` scheitern per SQL | erfüllt, 18 eigene Befehle je mit und ohne `recursive_triggers`, alle abgelehnt, Buch unverändert |
| Test für jede Ablehnung, Buch danach unverändert | erfüllt, alle Punkte der Planliste haben einen Test |
| Gleichzeitige Käufe überziehen nicht | erfüllt, zusätzlich mit 10 getrennten Prozessen geprüft: 2 gebucht, 8 abgelehnt |
| FIFO-Fälle und alle Zeilen der Buchungstabelle | erfüllt |
| Mengen und Bestände gehen genau auf, auch USDT | erfüllt, siehe Zufallsvergleich |
| Kein `float`, kein Netzaufruf | erfüllt, nur Standardbibliothek. `float` steht nur in Ablehnungstests |

**Zufallsvergleich:** 1000 zufällige Aufträge in 25 Büchern gegen eine eigene Rechnung mit Brüchen. 458 gebucht, 542 abgelehnt. Annahme, Bestände und FIFO-Teile stimmten immer überein.

**Finden die Tests Fehler?** 33 absichtlich eingebaute Fehler, 30 wurden entdeckt. Zwei der übrigen sind Befund 1 und 2. Der dritte (`COMMIT` statt `ROLLBACK`) ist im heutigen Code harmlos, weil das Speichern der letzte Schritt ist. Ein erster Lauf war ungültig, weil in der Kopie die Dateien für `test_guard.py` fehlten. Er wurde mit grünem Ausgangslauf wiederholt.

**Umfang:** Nur die fünf gemeldeten Dateien sind geändert. Keine Secrets, keine Orders, kein Zugriff auf mytrade. `data/` ist im Git ausgeschlossen.

### Festlegungen der Umsetzung
| Festlegung | Bewertung |
|---|---|
| Paare wie `BTCUSDT`, nur gegen USDT | passt zu `CLAUDE.md`. Ob es den Coin gibt, prüft das Buch nicht, das gehört zu Idee 002 |
| Euro-Kurs als Euro je 1 USDT | passt zum Plan. Plan 2 und der Kursabruf müssen dieselbe Richtung nutzen |
| Nur `Decimal`, auch `int` und Text abgelehnt | strenger als der Plan, vertretbar |
| Ablehnung bei mehr als 1000 Stellen | vertretbar, besser als stilles Runden. Lücke siehe Befund 3 |
| Pfad nur über `Ledger(pfad)` | erfüllt „Pfad einstellbar“. Eine Einstellung für den Server kommt mit Idee 004 |

### Neue Buchung per direktem SQL ohne Prüfung
Nach Plan vertretbar. Der Plan verlangt von der Datenbank nur den Schutz vor Ändern, Löschen und Überschreiben. Die fachlichen Prüfungen liegen im Python-Code.

Die Folge sollte bekannt sein: Eine so angehängte falsche Buchung überzieht das Konto oder macht das Buch unlesbar, beides wurde nachgestellt. Wegen des Löschschutzes hilft dann nur das Backup. Deshalb gilt: Nur `Ledger` schreibt in die Datei. Vorschlag für `plan`: diesen Satz bei den Risiken ergänzen.

## Nicht geprüft
- Lauf auf Python 3.10. Die Syntaxprüfung für 3.10 fand nichts, und beim Lesen fiel nichts Unverträgliches auf. Das ersetzt keinen Testlauf. Vor dem ersten Deploy nachholen.
- SQLite-Version auf lxdms. Geprüft wurde mit 3.50.4.
- Verhalten bei Stromausfall oder voller Platte.
- Steuerliche Richtigkeit, sie gehört zu Plan 2.
