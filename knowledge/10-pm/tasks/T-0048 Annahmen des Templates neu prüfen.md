---
id: T-0048
title: Annahmen des Templates neu prüfen
type: task
implements: []
infrastruktur: Wartung - Schritt 1 von /bootstrap am Template selbst, kein Fachbezug
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
tags: [topic/agents, stack/claude-code]
related: ["[[Umgebungs-Manifest]]"]
---

# T-0048 Annahmen des Templates neu prüfen

## Ziel

Alle Einträge im Umgebungs-Manifest sind gegen ihre Quelle geprüft. Die letzte Prüfung lag 129 Tage zurück.

## Akzeptanzkriterien

- [x] Jeder Eintrag trägt ein Prüfdatum und einen ehrlichen Zustand, auch `unknown`
- [x] Kleine Abweichungen behoben, größere als Aufgabe in `Ready`
- [x] Scharfschaltung nachgewiesen: acht von acht

## Kontext

- [[Umgebungs-Manifest]]
- Schritte 2 bis 4 von `/bootstrap` bewusst ausgelassen: Sie richten ein neues Projekt ein und
  würden hier Anforderungen, Board und Startgate des Templates zurücksetzen

## Agent

`claude-code` — Repo-Konfiguration, Hooks und Tests.

## Abhängigkeiten

- keine
