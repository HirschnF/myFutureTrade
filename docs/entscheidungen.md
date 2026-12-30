# Entscheidungen

Nur ergänzen, nie löschen.

## 2026-12-30 – Grundlagen (Frank)
- **Nur Spot, Börse MEXC.** Anbindung wird einmalig aus mytrade kopiert.
- **Steuerreport als PDF** auf Basis der Simulation, kein CSV-Import. Grund: Jahresfrist bei Krypto-Verkäufen.
- **Start mit BTC, ETH, SOL gegen USDT**, wählbar sind die 30 besten MEXC-Coins.
- **Anwendung läuft zentral auf lxdms**, Deploy-Verfahren wie bei mytrade.
- **GitHub-Repo** `HirschnF/myFutureTrade`.
- **`control` per Spracheingabe in Claude Desktop**, damit die anderen Agents eigenständig arbeiten.

## 2026-12-30 – Vorschläge von Claude, mit dem Plan freigegeben
- Nur Simulation. Echtgeld braucht einen eigenen Plan.
- „Beste Coins“ heißt: höchster USDT-Umsatz im 30-Tage-Schnitt, ohne Stablecoins und Hebel-Token.
- CoinMarketCap nur über die API, weil die Nutzungsbedingungen automatisches Auslesen verbieten.
- Höchstens zwei Rollen gleichzeitig, um das Nutzungslimit zu schonen.

## 2026-12-30 – Zusammenarbeit der Rollen (Frank)
- **`control` arbeitet mit Subagents**, nicht mit Nachrichten an andere offene Sitzungen. Grund: Es muss nur eine Sitzung offen sein, und Rückfragen kommen an einer Stelle an.
- Einzelne Rollen-Sitzungen sind für direkte Arbeit mit einer Rolle da. `plan` läuft nicht gleichzeitig in einer eigenen Sitzung und unter `control`.
