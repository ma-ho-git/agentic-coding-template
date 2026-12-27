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
- `git_guard.py`, `check_gate.py` oder `_common.py` ist beschädigt
- Der Hook braucht länger als 15 Sekunden

## Lösung

Im eigenen Terminal, außerhalb von Claude Code:

1. `python3 --version` — fehlt es, installieren oder als `python3` verfügbar machen
2. `python3 tools/check_armed.py` — zeigt, welcher Hook nicht antwortet
3. `git diff .claude/hooks` — was wurde zuletzt geändert? Die beschädigte Datei auf den letzten
   funktionierenden Stand zurücksetzen
4. Hilft nichts davon: in `.claude/settings.json` die Zeile `"onFailure": "block",` beim
   betroffenen Hook vorübergehend entfernen, reparieren, wieder eintragen

## Sackgassen

- Den Agenten um Reparatur bitten: Er ist ausgesperrt

## Vorbeugung

- Nach jeder Änderung an einem Hook `python3 tools/check_armed.py` ausführen
