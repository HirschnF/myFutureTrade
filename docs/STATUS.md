# Status

Pflegt nur die Rolle `plan`. Stand: 2026-12-30

## In Arbeit
- nichts

## Wartet auf Frank
- [Plan 2: Steuerauswertung und PDF-Report](plaene/2026-12-30_steuerauswertung-pdf.md): Entwurf, **Freigabe offen**. Plan 1 ist fertig. Vorher bestätigt Frank vier Annahmen: USDT voll mitrechnen, deutsche Zeit, Startguthaben als Kauf, Rundung erst in der Ausgabe.
- **Startguthaben der Simulation:** Frage noch nicht beantwortet, Empfehlung 10.000 USDT. Nötig erst vor dem ersten Simulationslauf.

## Als Nächstes
Reihenfolge ist ein Vorschlag. Jede Idee braucht erst einen Plan und Franks Freigabe.
1. [Handelsbuch und Steuerreport](ideen/001_handelsbuch-steuerreport.md) – Plan 1 ist erledigt, Plan 2 wartet auf Freigabe. Danach fehlt noch ein kleiner Plan für den Abruf des Euro-Kurses, vorher die Coinbase-Bedingungen ganz lesen
2. [MEXC-Anbindung und Coin-Auswahl](ideen/002_mexc-coin-auswahl.md)
3. [CoinMarketCap als Datenquelle](ideen/003_coinmarketcap.md)
4. [Python-Update auf lxdms](ideen/005_python-update-lxdms.md), vor dem ersten Deploy
5. [Betrieb auf lxdms](ideen/004_betrieb-lxdms.md)

## Termine
- **Vor einer Strategie mit sehr vielen Trades:** Tempo des Handelsbuchs messen, siehe [Idee 006](ideen/006_nacharbeit-handelsbuch.md)
- **Vor dem ersten Deploy:** Tests auf Python 3.10 laufen lassen. Bisher nur auf 3.14 gelaufen.
- Ende Januar 2027: Rechtsstand zur Jahresfrist neu prüfen (`recherche`)

## Erledigt
- 2026-12-30: **v0.2.1** [Nacharbeit am Handelsbuch](plaene/2026-12-30_handelsbuch-nacharbeit.md), [Review](reviews/2026-12-30_handelsbuch-nacharbeit.md) bestanden
- 2026-12-30: **v0.2.0** [Plan 1: Handelsbuch und FIFO](plaene/2026-12-30_handelsbuch-steuerreport.md), [Review](reviews/2026-12-30_handelsbuch.md) bestanden
- 2026-12-30: [Recherche Steuerregeln und Euro-Kurs](recherche/2026-12-30_steuerregeln-euro-kurs.md)
- 2026-12-30: [Recherche PDF-Bibliothek](recherche/2026-12-30_pdf-bibliothek.md), Installation noch ungetestet
- 2026-12-30: Ordner geöffnet, `control` in Claude Desktop und Spracheingabe von Frank erfolgreich getestet
- 2026-12-30: Projektgerüst v0.1.0
