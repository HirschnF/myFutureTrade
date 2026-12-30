# Idee 002: MEXC-Anbindung und Coin-Auswahl

**Quelle:** Frank, 2026-12-30

- Spot-Teil aus `C:\Tools\mytrade\trading\mexc_api.py` einmalig kopieren, ohne Futures, Hebel und Orders.
- Liste der 30 besten Coins: höchster USDT-Umsatz im 30-Tage-Schnitt, ohne Stablecoins und Hebel-Token, täglich erneuert.
- Schöne Auswahl in der Oberfläche: Suche, Kurs, Tagesänderung, Schalter je Coin (`frontend`).
- Vorausgewählt sind BTC, ETH und SOL gegen USDT.
- Fällt ein gewählter Coin aus der Liste, bleibt er aktiv, bis Frank ihn abwählt. Offene Positionen laufen nach dem Abwählen bis zum Verkauf weiter.
