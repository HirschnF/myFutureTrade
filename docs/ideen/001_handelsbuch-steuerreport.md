# Idee 001: Handelsbuch und Steuerreport

**Quelle:** Frank, 2026-12-30

- Das Handelsbuch speichert jeden Kauf einzeln: Zeitpunkt, Menge, Preis, Gebühr, Euro-Kurs mit Quelle.
- Verkäufe werden nach FIFO zugeordnet.
- Der PDF-Report zeigt je Verkauf Kauf- und Verkaufsdatum, Haltedauer, Kosten, Erlös, Gebühren und Gewinn in Euro. Verkäufe innerhalb und nach der Jahresfrist stehen getrennt, mit Summe je Steuerjahr.
- Grundlage ist die Simulation, der Vermerk steht auf jeder Seite.

**Vorher klären (recherche):** aktueller Rechtsstand zu § 23 EStG, Freigrenze, FIFO, Gebühren und Tausch von Coin gegen USDT. Quelle für den Euro-Kurs zu USDT. PDF-Bibliothek für Python 3.10 und 3.14.
