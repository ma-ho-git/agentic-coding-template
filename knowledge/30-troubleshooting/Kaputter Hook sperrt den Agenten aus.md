---
title: Kaputter Hook sperrt den Agenten aus
type: troubleshooting
tags: [topic/agents, stack/claude-code]
status: active
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-03-27
occurrences: 0
error_text: []
related: ["[[ADR-0015 Starre Hooks versagen geschlossen]]", "[[00-index]]"]
---

# Kaputter Hook sperrt den Agenten aus

## Kurz

Jeder Befehl oder jede Dateiänderung wird abgelehnt, auch harmlose. Das ist Absicht: Eine
Leitplanke, die nicht prüfen kann, lässt nichts durch. **Reparieren muss der Mensch**, der Agent
kommt nicht mehr heran.

## Symptom

```
PreToolUse:Bash hook error: ... failed; blocking because onFailure is "block"
[RIGID] This guardrail crashed, so the call was not checked and is refused.
```

## Kontext

- Absichtlich herbeigeführt in T-0049, noch nicht im Alltag aufgetreten. Kein `error_text`: Ein
  abgelehnter Aufruf löst keinen Abruf aus, und der Agent könnte die Lösung nicht ausführen

## Ursache

- `python3` fehlt oder heißt anders. Unter Windows heißt der Befehl oft `python` oder `py`
- `git_guard.py`, `check_gate.py`, `check_secret_files.py` oder `_common.py` ist beschädigt
- Der Hook braucht länger als 15 Sekunden

## Lösung

Im eigenen Terminal, außerhalb von Claude Code, im Projektordner:

1. `python3 --version` — kommt keine Versionsnummer, fehlt der Befehl: weiter bei „Windows"
   oder Python installieren
2. `python3 tools/check_armed.py` — startet jeden Hook so, wie Claude Code es tut. `FAILED`
   zeigt den defekten
3. Die defekte Datei zurückholen, hier am Beispiel `git_guard.py`:
   - Änderung noch nicht committet: `git restore --staged --worktree .claude/hooks/git_guard.py`
   - Schon committet: `git log --oneline -- .claude/hooks/git_guard.py`, dann mit der Kennung
     eines früheren Stands `git restore --source=<Kennung> .claude/hooks/git_guard.py`
   - Das Gleiche für `_common.py`, das alle Hooks benutzen
4. Hilft nichts davon: in `.claude/settings.json` ganz oben `"disableAllHooks": true,`
   eintragen. Dann läuft **keine** Leitplanke mehr beim Werkzeugaufruf, nur noch Commit und CI.
   Den Agenten reparieren lassen und die Zeile **wieder entfernen**

### Windows

Heißt Python dort nur `python` oder `py`, gibt es zwei Wege (nach Dokumentation, nicht unter
Windows ausprobiert):

- Python aus dem Microsoft Store installieren, das bringt den Befehl `python3` mit
- Oder in `.claude/settings.json` jedes `python3` durch `python` ersetzen. Das gilt dann für
  alle, die das Repo benutzen

Danach Claude Code neu starten und Schritt 2 wiederholen.

## Sackgassen

- Den Agenten um Reparatur bitten, solange die Hooks aktiv sind
- Nur `"onFailure": "block"` entfernen: Ein Absturz im Skript endet mit Exit-Code 2 und blockiert
  auch ohne dieses Feld

## Vorbeugung

- Nach jeder Änderung an einem Hook `python3 tools/check_armed.py` ausführen
