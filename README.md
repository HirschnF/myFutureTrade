# myFutureTrade · v0.1.0

Simulierter Spot-Handel mit Kryptowährungen an MEXC, geplant und gebaut von mehreren Claude-Agents.
**Stand:** Das Projektgerüst steht, Trading-Code gibt es noch nicht.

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
| v0.1.0 | Projektgerüst: Rollen, Regeln, Übergaben, Sperren |
