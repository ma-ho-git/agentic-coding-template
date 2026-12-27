---
id: T-0050
title: Regelsatz für ruff festschreiben
type: task
implements: ["[[REQ-0018 Das Template hält seine eigenen Vorgaben ein]]"]
infrastruktur: 
status: review
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 
tags: [topic/agents, stack/claude-code]
related: ["[[Umgebungs-Manifest]]"]
---

# T-0050 Regelsatz für ruff festschreiben

## Ziel

Punkt 4 der Definition of Done („keine neuen Linter-Befunde") ist wieder prüfbar.

## Akzeptanzkriterien

- [x] Regelsatz und Python-Version liegen in einer Konfigurationsdatei im Repo
- [x] `ruff check .` meldet 0 Befunde
- [x] Jede abgeschaltete Regel hat einen Grund
- [x] Die CI führt denselben Befehl aus

## Kontext

- Ohne Konfiguration gelten die Standardregeln der jeweils installierten Version. ruff ändert
  sie zwischen Versionen, zuletzt in 0.17.0
- Stand 2026-12-27 mit ruff 0.16.9: 281 Befunde, davon 177 zur Schreibweise von `format()`.
  Die Fehlerregeln (`E4`, `E7`, `E9`, `F`) sind sauber

## Agent

`claude-code` — Repo-Konfiguration, Hooks und Tests.

## Abhängigkeiten

- keine
