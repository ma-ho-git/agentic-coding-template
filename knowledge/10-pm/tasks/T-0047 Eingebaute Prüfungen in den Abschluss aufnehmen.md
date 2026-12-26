---
id: T-0047
title: Eingebaute Prüfungen in den Abschluss aufnehmen
type: task
implements: ["[[REQ-0029 Eingebaute Prüfungen gehören zum Abschluss]]"]
status: doing
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished:
tags: [topic/agents, stack/claude-code]
related: ["[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# T-0047 Eingebaute Prüfungen in den Abschluss aufnehmen

## Anforderung

[[REQ-0029 Eingebaute Prüfungen gehören zum Abschluss]], vollständig.

## Ziel

Eine Codeaufgabe wird erst nach drei benannten Prüfungen abgeschlossen, und das Ergebnis steht in der Aufgabe.

## Akzeptanzkriterien

- [ ] Definition of Done und `/task-done` nennen alle drei Prüfungen mit Zuständigkeit
- [ ] Die Aufgabenvorlage hat einen Abschnitt „Prüfung"
- [ ] Fehlende Prüfung und Ersatzweg sind geregelt
- [ ] An den Codeaufgaben T-0045 und T-0046 vorgeführt

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Abhängigkeiten

- [[T-0046 Wissen zur Aufgabe auflisten]]
