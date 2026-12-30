# myFutureTrade · v0.2.1

Simulierter Spot-Handel mit Kryptowährungen an MEXC, geplant und gebaut von mehreren Claude-Agents.
**Stand:** Handelsbuch und FIFO-Zuordnung sind fertig. Strategie, Steuerreport und Oberfläche gibt es noch nicht.

## Sitzung öffnen
| Weg | Wirkung |
|---|---|
| `claude` in `C:\Tools\myFutureTrade` | Claude fragt nach dem Agent |
| `claude --agent plan` | öffnet direkt mit der Rolle, ihre Werkzeug-Sperren gelten technisch |
| `/rolle plan` | setzt oder wechselt die Rolle in einer offenen Sitzung |
| Claude Desktop, Bereich Code | Ordner wählen, Rolle nennen, z. B. „Control“ |

## Rollen
- **control**: Ansprechpartner für Sprache und Text, startet die anderen Rollen
- **plan**: Git, Backlog, Pläne
- **umsetzung**: Code und Tests
- **review**: Code-Review bei Bedarf
- **recherche**: Informationen aus dem Web
- **frontend**: Oberfläche, UX und Server lxdms

Die Regeln stehen in [CLAUDE.md](CLAUDE.md), der aktuelle Stand in [docs/STATUS.md](docs/STATUS.md).

## Versionsverlauf
| Version | Änderung |
|---|---|
| v0.2.1 | Handelsbuch lehnt zu lange Euro-Kurse ab, Tests gegen stilles Runden |
| v0.2.0 | Handelsbuch mit unveränderlichen Buchungen, FIFO-Zuordnung für Coins und USDT |
| v0.1.0 | Projektgerüst: Rollen, Regeln, Übergaben, Sperren |
