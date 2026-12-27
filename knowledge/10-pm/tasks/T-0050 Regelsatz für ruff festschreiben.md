---
id: T-0050
title: Regelsatz für ruff festschreiben
type: task
implements: ["[[REQ-0018 Das Template hält seine eigenen Vorgaben ein]]"]
infrastruktur: 
status: done
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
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

## Prüfung

2026-12-27, Umfang: Commit `0af1f38`.

- **`code-reviewer`:** gelaufen. Behoben: Bruch unter Python 3.9, S603 galt nicht für Produktcode,
  lückenhafte Tests, Auto-Fix-Befehl im Python-Profil, Testklassen, unzutreffende Begründungen
- **`/security-review`:** Prüfung als Unteragent mit demselben Auftrag, keine Schwachstelle ab
  Konfidenz 8. Die Syntaxbäume der starren Hooks sind vor und nach der Änderung gleich
- **`/code-review`:** gelaufen, 5 Befunde angezeigt, alle behoben
- Zehn Wege, eine Regel still abzuschalten, an Kopien ausprobiert: alle werden erkannt
- Der Bruch unter Python 3.9 hat keinen eigenen Test, weil die Suite in der CI mit 3.11 läuft.
  Einmal von Hand geprüft: 277 Tests grün unter 3.9
