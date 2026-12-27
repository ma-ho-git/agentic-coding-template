---
id: T-0047
title: Eingebaute Prüfungen in den Abschluss aufnehmen
type: task
implements: ["[[REQ-0029 Eingebaute Prüfungen gehören zum Abschluss]]"]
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

# T-0047 Eingebaute Prüfungen in den Abschluss aufnehmen

## Anforderung

[[REQ-0029 Eingebaute Prüfungen gehören zum Abschluss]], vollständig.

## Ziel

Eine Codeaufgabe wird erst nach drei benannten Prüfungen abgeschlossen, und das Ergebnis steht in der Aufgabe.

## Akzeptanzkriterien

- [x] Definition of Done und `/task-done` nennen alle drei Prüfungen mit Zuständigkeit
- [x] Die Aufgabenvorlage hat einen Abschnitt „Prüfung"
- [x] Fehlende Prüfung und Ersatzweg sind geregelt
- [x] An den Codeaufgaben T-0045 und T-0046 vorgeführt

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Prüfung

Selbst nur Regeln und Vorlagen, aber im gemeinsamen Diff mitgeprüft. Was gelaufen ist und was
daraus wurde: [[T-0045 Notiz beim Fehlschlag einspielen]], [[T-0046 Wissen zur Aufgabe auflisten]].

## Abhängigkeiten

- [[T-0046 Wissen zur Aufgabe auflisten]]
