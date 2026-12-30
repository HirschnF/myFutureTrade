# Idee 005: Python-Update auf lxdms

**Quelle:** [Recherche PDF-Bibliothek](../recherche/2026-12-30_pdf-bibliothek.md), von Frank am 2026-12-30 als Idee aufgenommen („Ja, aufnehmen“). Das ist keine Zustimmung zu einer Änderung am Server.

- Auf lxdms läuft Python 3.10. Laut Recherche liefert das Python-Projekt dafür seit Oktober 2026 keine Updates mehr, auch keine Sicherheitsupdates.
- Neuere Versionen von reportlab und Pillow brauchen Python 3.11 oder höher. Bis dahin bleiben wir auf älteren Versionen, und Pillow 12.3.0 hat bekannte Sicherheitslücken.
- **mytrade läuft auf demselben Server und darf nicht gestört werden.** Vorschlag: ein neueres Python zusätzlich installieren, nur für myFutureTrade und in eigener Umgebung. Das vorhandene Python 3.10 bleibt unverändert.

**Vorher klären:** Linux-Version des Servers und ob sie Python 3.10 selbst noch mit Updates versorgt (`frontend`, nur lesen). Welche Python-Version passt, und wie kommt sie sicher auf den Server (`recherche`)?

**Bezug und Reihenfolge (Vorschlag):**
1. Handelsbuch und Steuerreport (Idee 001) wartet nicht darauf und wird für 3.10 und 3.14 gebaut.
2. Diese Idee kommt **vor** dem ersten Deploy aus [Idee 004](004_betrieb-lxdms.md). Dann startet der Dienst gleich mit dem neuen Python und muss nicht später umgestellt werden.
3. Danach reportlab und Pillow anheben und die Regel „läuft auch auf 3.10“ in der `CLAUDE.md` anpassen.

Jede Änderung am Server braucht einen eigenen Plan und Franks Ja.
