# Idee 006: Nacharbeit am Handelsbuch

**Quelle:** [Review Handelsbuch](../reviews/2026-12-30_handelsbuch.md), 2026-12-30, vier Befunde der Schwere niedrig

1. **Test für FIFO ohne Runden:** Kein Test bemerkt, wenn `fifo.py` still rundet. Zwei Käufe zu je `1.0000000000000000000000000000000000001`, Verkäufe `0.3` und `1.7`, feste Teilmengen erwarten.
2. **Test für den Bestand:** Startguthaben `1E+990` und Kauf von `1E-20` muss abgelehnt werden. Der Code tut das, ein Test fehlt.
3. **Euro-Kurs begrenzen:** Die Grenze von 1000 Stellen gilt nicht für den Euro-Kurs. Ein überlanger Kurs würde gespeichert, ließe sich nicht auswerten und nicht mehr korrigieren.
4. **Tempo:** Jede Buchung rechnet das ganze Buch neu, bei 1000 Buchungen rund 0,05 Sekunden. Nur neu messen, bevor eine Strategie mit sehr vielen Trades läuft.

**Vorschlag:** Punkte 1 bis 3 als kleiner Fix (`fix/handelsbuch-nacharbeit`) vor Plan 2 und vor der ersten echten Buchung. Punkt 4 erst bei Bedarf. Braucht einen kurzen Plan und Franks Freigabe.
