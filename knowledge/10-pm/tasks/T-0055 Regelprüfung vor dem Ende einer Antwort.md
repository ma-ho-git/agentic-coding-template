---
id: T-0055
title: Regelprüfung vor dem Ende einer Antwort
type: task
implements: ["[[REQ-0031 Rote Prüfungen gehen vor dem Ende zurück an den Agenten]]"]
infrastruktur:
status: ready
priority: mittel
agent: claude-code
owner:
created: 2026-12-27
started:
finished:
tags: [topic/guardrails, stack/python]
related: ["[[Spec Kit mit spec-gates im Vergleich]]", "[[ADR-0006 Zwei Klassen von Leitplanken]]"]
---

# T-0055 Regelprüfung vor dem Ende einer Antwort

## Anforderung

REQ-0031: Verstoßen geänderte Dateien gegen eine starre Regel, gehen die Befunde vor dem Ende einmal an den Agenten
zurück.

## Ziel

Der Agent meldet nicht mehr „fertig“, während die Regelprüfung rot ist, ohne es zu merken.

## Akzeptanzkriterien

- [ ] Vor dem Code: Einordnung in die Klassen der Leitplanken entschieden und als ADR festgehalten
- [ ] Geprüft werden nur nicht eingecheckte Dateien, auch neue, mit den Prüfungen vom Commit
- [ ] Beim ersten Ende gehen die Befunde zurück, beim zweiten darf der Agent enden
- [ ] Flexible Hinweise halten nicht auf; ohne Änderung oder Verstoß erscheint nichts
- [ ] Absturz oder Zeitüberschreitung: Der Agent darf enden, die Meldung ist sichtbar
- [ ] Höchstens 5 Sekunden bei 20 geänderten Dateien, gemessen
- [ ] `check_armed.py` weist die Prüfung nach
- [ ] `.claude/rules/guardrails.md` nennt sie, auch dass sie **nicht** geschlossen versagt
- [ ] Je Punkt ein Test, der vorher rot war

## Kontext

- Ereignis `Stop` in Claude Code. Verhalten und Felder vor dem Bau an der aktuellen Dokumentation prüfen
- Vorbild als Idee, nicht als Code: `verify-quality.sh` aus `spec-gates`


## Agent

`claude-code` — Code mit Tests

## Abhängigkeiten

- [[T-0053 git_guard erkennt weitere Schreibweisen]] zuerst: Der Commit ist das Netz für beide Anforderungen, und die Prüfung dort lässt sich
  derzeit umgehen

## Prüfung

- `code-reviewer`:
- `/code-review`:
- `/security-review`:

## Notizen

- keine
