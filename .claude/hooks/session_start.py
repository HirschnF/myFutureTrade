"""SessionStart hook: remind Claude to ask for the role of this session."""
import json
import sys

ROLES = ("control", "plan", "umsetzung", "review", "recherche", "frontend")

data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
role = data.get("agent_type") or ""
if role in ROLES:
    text = f"Diese Sitzung hat bereits die Rolle {role}. Nicht nach der Rolle fragen, zuerst docs/STATUS.md lesen."
else:
    text = (
        "Die Rolle dieser Sitzung ist noch offen. Nennt Franks erste Nachricht keine Rolle, "
        "frage zuerst: Für welchen Agent öffnen wir die Sitzung? Zur Wahl: " + ", ".join(ROLES) + ". "
        "Wurde die Rolle in diesem Gespräch schon gewählt, bleibt sie gültig."
    )
out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
sys.stdout.write(json.dumps(out))  # ASCII-escaped, safe for any console code page
