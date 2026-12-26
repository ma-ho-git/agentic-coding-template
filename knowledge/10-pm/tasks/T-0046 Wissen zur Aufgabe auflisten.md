---
id: T-0046
title: Wissen zur Aufgabe auflisten
type: task
implements: ["[[REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen]]"]
status: review
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished:
tags: [topic/agents, stack/claude-code]
related: ["[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# T-0046 Wissen zur Aufgabe auflisten

## Anforderung

[[REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen]], vollständig.

## Ziel

`/task-next` nennt vorhandene Notizen und Entscheidungen zur Aufgabe, bevor der erste Test entsteht.

## Akzeptanzkriterien

- [ ] `tools/task_context.py` liefert höchstens fünf Einträge mit Grund
- [ ] Leeres Ergebnis und unbekannte Aufgabe sind unterscheidbar
- [ ] An allen vorhandenen Aufgaben gemessen
- [ ] `/task-next` ruft das Werkzeug auf

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Abhängigkeiten

- keine
