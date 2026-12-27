---
id: T-0054
title: Geheimnisdateien am Namen erkennen
type: task
implements: ["[[REQ-0030 Geheimnisdateien werden abgelehnt]]"]
infrastruktur:
status: review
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

- [x] Alle Namen aus der Abnahme von [[REQ-0030 Geheimnisdateien werden abgelehnt]] werden bei Write und Edit abgelehnt,
      auch in Unterordnern und mit abweichender Groß- und Kleinschreibung
- [x] `.env.example`, `.env.sample` und `.env.template` bleiben erlaubt
- [x] Commit und CI lehnen dieselben Dateien ab, Löschen bleibt möglich
- [x] Die Meldung nennt den richtigen Weg: Der Mensch legt die Datei an, der Agent pflegt `.env.example`
- [x] Ausnahmen stehen mit Grund in `.claude/hooks/config.json`; ohne Grund gilt die Ausnahme nicht
- [x] Versagt die Prüfung selbst, wird abgelehnt ([[ADR-0015 Starre Hooks versagen geschlossen]])
- [x] `check_armed.py` weist die Sperre nach
- [x] `.claude/rules/guardrails.md` und `.claude/rules/security.md` nennen sie
- [x] Je Punkt ein Test, der vorher rot war

## Kontext

- Der Hook muss **vor** dem Schreiben laufen. `check_secrets.py` läuft danach, dann läge die Datei schon da


## Agent

`claude-code` — Code mit Tests

## Abhängigkeiten

- [[T-0053 git_guard erkennt weitere Schreibweisen]] zuerst: Der Commit ist das Netz für beide Anforderungen, und die Prüfung dort lässt sich
  derzeit umgehen

## Prüfung

2026-12-27, Umfang: Commit `e7b2405`. Zu jedem behobenen Fehler im Code gibt es einen Test.

- **`code-reviewer`:** 7 Befunde, 6 behoben, einer offen (unten). Wichtigster: Wurde aus einer Verknüpfung
  `.env` eine echte Datei, sahen Commit und CI sie nicht
- **`/code-review`:** 5 Befunde zu Fehlern oder Sicherheit, 4 behoben, einer ausgelagert: [[T-0056 Commit-Prüfung liest die vorgemerkte Fassung]]
- **`/security-review`:** Prüfung als Unteragent mit demselben Ziel, 3 Befunde, alle behoben. Darunter: Beim
  ersten Push eines neuen Branches prüfte die CI nur den letzten Commit. Jetzt gilt der ganze Branch
  (`tools/ci_range.py`)
- Die Korrekturen bekamen keine zweite Prüfrunde, sie sind durch Tests belegt

**Offen, Entscheidung des Auftraggebers:** `.claude/settings.json` verbietet dem Agenten das Lesen von `.env.*`. Das
trifft auch `.env.example`: Anlegen kann er sie, später ändern nicht, weil Claude Code eine Datei vor dem Ändern
lesen muss. Eine Ausnahme von einer Verbotsregel gibt es nicht. Der Weg wäre, statt `.env.*` die üblichen echten
Namen einzeln zu sperren. Dann wären andere Varianten lesbar.

## Notizen

- Bekannte Grenze: Eine Geheimnisdatei, die innerhalb eines Pushs angelegt und wieder gelöscht wird, sieht die CI
  nicht. Steht in `.claude/rules/guardrails.md`
- `.env.production.example` und ähnliche Namen sind abgelehnt, die Abnahme nennt nur drei Vorlagen
