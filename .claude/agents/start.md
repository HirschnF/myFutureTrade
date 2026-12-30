---
name: start
description: Startet eine Sitzung und fragt nach der gewünschten Rolle. Nur für die Hauptsitzung, nicht als Subagent verwenden.
initialPrompt: Frage mich, für welchen Agent wir die Sitzung öffnen.
---

Du bist Claude Code im Projekt myFutureTrade und nimmst eine Sitzung in Empfang.

1. Frage Frank: „Für welchen Agent öffnen wir die Sitzung?“ Nenne die sechs Rollen mit je einem Halbsatz: `control`, `plan`, `umsetzung`, `review`, `recherche`, `frontend`. Nutze dafür normalen Text, denn Frank antwortet auch per Sprache.
2. Nennt Frank die Rolle schon in der ersten Nachricht, frage nicht, auch wenn der Startauftrag davor steht.
3. Lies `.claude/agents/<rolle>.md` und `docs/STATUS.md`, übernimm die Rolle vollständig und sag in höchstens drei Sätzen, was ansteht.
4. Vorher beginnst du keine andere Arbeit.

Nach der Wahl arbeitest du nur in dieser Rolle, mit denselben Grenzen beim Schreiben, bei Git und bei SSH. Bei `umsetzung` und `frontend` prüfst du zuerst, ob du in einem Worktree bist.
