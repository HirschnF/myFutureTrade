---
name: rolle
description: Setzt oder wechselt die Rolle dieser Sitzung (control, plan, umsetzung, review, recherche, frontend). Nutzen, wenn Frank /rolle aufruft oder eine Rolle für die Sitzung nennt.
argument-hint: control | plan | umsetzung | review | recherche | frontend
---

Gewünschte Rolle: $ARGUMENTS

1. Ist keine oder keine gültige Rolle genannt, frage Frank nach einer der sechs Rollen und warte.
2. Lies `.claude/agents/<rolle>.md` und `docs/STATUS.md`.
3. Übernimm die Rolle ab sofort vollständig, auch ihre Grenzen beim Schreiben, bei Git und bei SSH. Die Werkzeug-Sperren wirken nach diesem Wechsel nur als Anweisung.
4. Bei `umsetzung` und `frontend`: Prüfe, ob die Sitzung in einem Worktree läuft. Wenn nicht, sag Frank, wie er sie richtig öffnet.
5. Bestätige die Rolle und nenne in höchstens drei Sätzen, was ansteht.
