---
id: T-0056
title: Commit-Prüfung liest die vorgemerkte Fassung
type: task
implements: ["[[REQ-0009 Kein Code mit bekannten Sicherheitslücken]]"]
infrastruktur:
status: ready
priority: mittel
agent: claude-code
owner:
created: 2026-12-27
started:
finished:
tags: [topic/guardrails, stack/python]
related: ["[[T-0054 Geheimnisdateien am Namen erkennen]]", "[[ADR-0012 Durchsetzung an drei Ankerpunkten]]"]
---

# T-0056 Commit-Prüfung liest die vorgemerkte Fassung

## Anforderung

REQ-0009: Geheimnisse dürfen nicht ins Repository gelangen.

## Ziel

Beim Commit wird geprüft, was wirklich eingecheckt wird, nicht was gerade auf der Platte liegt.

## Akzeptanzkriterien

- [ ] Ein Geheimnis in der vorgemerkten Fassung wird abgelehnt, auch wenn die Datei auf der Platte schon bereinigt
      oder gelöscht ist
- [ ] Ein Geheimnis, das nur auf der Platte steht und nicht vorgemerkt ist, hält den Commit nicht auf
- [ ] Contract- und Aufgabenprüfung urteilen über dieselbe Fassung
- [ ] Je Punkt ein Test, der vorher rot war

## Kontext

- Gefunden bei der Prüfung von [[T-0054 Geheimnisdateien am Namen erkennen]]
- `tools/ci_check.py` liest die Datei von der Platte, zwei der Hooks lesen sie noch einmal selbst
- In der CI tritt das nicht auf: Dort liegt genau die eingecheckte Fassung

## Agent

`claude-code` — Code mit Tests

## Abhängigkeiten

- keine

## Prüfung

- `code-reviewer`:
- `/code-review`:
- `/security-review`:

## Notizen

- keine
