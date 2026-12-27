---
id: T-0046
title: Wissen zur Aufgabe auflisten
type: task
implements: ["[[REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen]]"]
status: done
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished: 2026-12-27
tags: [topic/agents, stack/claude-code]
related: ["[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# T-0046 Wissen zur Aufgabe auflisten

## Anforderung

[[REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen]], vollständig.

## Ziel

`/task-next` nennt vorhandene Notizen und Entscheidungen zur Aufgabe, bevor der erste Test entsteht.

## Akzeptanzkriterien

- [x] `tools/task_context.py` liefert höchstens fünf Einträge mit Grund
- [x] Leeres Ergebnis und unbekannte Aufgabe sind unterscheidbar
- [x] An allen vorhandenen Aufgaben gemessen
- [x] `/task-next` ruft das Werkzeug auf

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Prüfung

Gelaufen am 2026-12-26 über den gemeinsamen Diff von T-0045, T-0046 und T-0047.

- `code-reviewer`: gelaufen
- `/code-review`: gelaufen
- `/security-review`: im ersten Anlauf gescheitert, `origin/HEAD` fehlte
  ([[security-review scheitert ohne origin-HEAD]]), danach gelaufen. Statt einer eigenen
  Gegenprüfung des Befunds wurde er nachgestellt

Behoben, jeweils mit Test:

- Dateien, die sehr viele Notizen nennen, fielen ohne Meldung weg. Sie werden jetzt mit Anzahl
  genannt
- Dateien wurden nur am Namen verglichen, nicht am Pfad

## Abhängigkeiten

- keine
