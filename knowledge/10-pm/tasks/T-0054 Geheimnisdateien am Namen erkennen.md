---
id: T-0054
title: Geheimnisdateien am Namen erkennen
type: task
implements: ["[[REQ-0030 Geheimnisdateien werden abgelehnt]]"]
infrastruktur:
status: doing
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished:
tags: [topic/guardrails, stack/python]
related: ["[[Spec Kit mit spec-gates im Vergleich]]", "[[REQ-0009 Kein Code mit bekannten Sicherheitslücken]]"]
---

# T-0054 Geheimnisdateien am Namen erkennen

## Anforderung

REQ-0030: Dateien, die ihrem Namen nach Geheimnisse enthalten, legt der Agent nicht an, und niemand checkt sie ein.

## Ziel

Eine `.env` oder ein privater Schlüssel wird beim Schreiben, beim Commit und in der CI abgelehnt.

## Akzeptanzkriterien

- [ ] Alle Namen aus der Abnahme von [[REQ-0030 Geheimnisdateien werden abgelehnt]] werden bei Write und Edit abgelehnt,
      auch in Unterordnern und mit abweichender Groß- und Kleinschreibung
- [ ] `.env.example`, `.env.sample` und `.env.template` bleiben erlaubt
- [ ] Commit und CI lehnen dieselben Dateien ab, Löschen bleibt möglich
- [ ] Die Meldung nennt den richtigen Weg: Der Mensch legt die Datei an, der Agent pflegt `.env.example`
- [ ] Ausnahmen stehen mit Grund in `.claude/hooks/config.json`; ohne Grund gilt die Ausnahme nicht
- [ ] Versagt die Prüfung selbst, wird abgelehnt ([[ADR-0015 Starre Hooks versagen geschlossen]])
- [ ] `check_armed.py` weist die Sperre nach
- [ ] `.claude/rules/guardrails.md` und `.claude/rules/security.md` nennen sie
- [ ] Je Punkt ein Test, der vorher rot war

## Kontext

- Der Hook muss **vor** dem Schreiben laufen. `check_secrets.py` läuft danach, dann läge die Datei schon da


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
