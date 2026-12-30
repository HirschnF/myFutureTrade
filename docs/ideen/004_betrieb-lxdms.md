# Idee 004: Betrieb auf lxdms

**Quelle:** Frank, 2026-12-30

- `deploy.sh`, systemd-Dienst und sudoers-Regel aus mytrade übernehmen, ohne die Teile für Trade-Prüfer und Tagesanalysen.
- Beibehalten: Tests des neuen Stands in einer Kopie, Backup der Laufzeitdaten, `git pull`, Neustart.
- Ordner `~/myFutureTrade`, Dienst `myfuturetrade.service`, Port 5001, eigener Backup-Name.
- Braucht einmalig sudo auf dem Server und Lesezugriff auf das GitHub-Repo.
- Sinnvoll ab der ersten lauffähigen Version.
