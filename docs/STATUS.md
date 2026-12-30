# Status

Pflegt nur die Rolle `plan`. Stand: 2026-12-30

## In Arbeit
- `umsetzung`: [Plan 1: Handelsbuch und FIFO](plaene/2026-12-30_handelsbuch-steuerreport.md), von Frank am 2026-12-30 freigegeben, Branch `feature/handelsbuch`

## Wartet auf Frank
- **Modelle in die Rollendateien eintragen:** entschieden, aber noch nicht eingetragen, siehe [Entscheidungen](entscheidungen.md). `plan` darf `.claude/` nicht ändern.
- [Plan 2: Steuerauswertung und PDF-Report](plaene/2026-12-30_steuerauswertung-pdf.md): Entwurf, **Freigabe offen**, startet nach Plan 1. Vorher bestätigt Frank vier Annahmen: USDT voll mitrechnen, deutsche Zeit, Startguthaben als Kauf, Rundung erst in der Ausgabe.
- **Startguthaben der Simulation:** Frage noch nicht beantwortet, Empfehlung 10.000 USDT. Nötig erst vor dem ersten Simulationslauf.

## Als Nächstes
Reihenfolge ist ein Vorschlag. Jede Idee braucht erst einen Plan und Franks Freigabe.
1. [Handelsbuch und Steuerreport](ideen/001_handelsbuch-steuerreport.md) – zwei Pläne liegen vor, siehe oben. Danach fehlt noch ein kleiner Plan für den Abruf des Euro-Kurses, vorher die Coinbase-Bedingungen ganz lesen
2. [MEXC-Anbindung und Coin-Auswahl](ideen/002_mexc-coin-auswahl.md)
3. [CoinMarketCap als Datenquelle](ideen/003_coinmarketcap.md)
4. [Python-Update auf lxdms](ideen/005_python-update-lxdms.md), vor dem ersten Deploy
5. [Betrieb auf lxdms](ideen/004_betrieb-lxdms.md)

## Termine
- Ende Januar 2027: Rechtsstand zur Jahresfrist neu prüfen (`recherche`)

## Erledigt
- 2026-12-30: [Recherche Steuerregeln und Euro-Kurs](recherche/2026-12-30_steuerregeln-euro-kurs.md)
- 2026-12-30: [Recherche PDF-Bibliothek](recherche/2026-12-30_pdf-bibliothek.md), Installation noch ungetestet
- 2026-12-30: Ordner geöffnet, `control` in Claude Desktop und Spracheingabe von Frank erfolgreich getestet
- 2026-12-30: Projektgerüst v0.1.0
