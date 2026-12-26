---
title: Eingebaute Prüfungen gehören zum Abschluss
type: requirement
ebene: detail
kategorie: organisatorisch
prioritaet: soll
stufe: Wissensabruf und Prüfung
quelle: Vorschlag des Agenten vom 2026-10-02 auf Nachfrage von Marcus (Auftraggeber), beauftragt am 2026-12-26 — "[[Szenario]]"
nachweis: review
status: vereinbart
tasks: ["[[T-0047 Eingebaute Prüfungen in den Abschluss aufnehmen]]"]
tags: [topic/requirements, topic/agents]
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-12-26
related: ["[[Rahmen und Startgate]]", "[[REQ-0009 Kein Code mit bekannten Sicherheitslücken]]", "[[REQ-0011 Prüfbare Vorgaben werden durchgesetzt, nicht empfohlen]]"]
---

# REQ-0029 Eingebaute Prüfungen gehören zum Abschluss

## Anforderung

Bevor eine Aufgabe mit geändertem Quellcode abgeschlossen wird, müssen neben dem eigenen
`code-reviewer` auch die eingebauten Prüfungen `/code-review` und `/security-review` gelaufen
und ihre Befunde beantwortet sein.

## Begründung

Der eigene Prüfer kennt die Projektregeln, die eingebauten suchen allgemein nach Fehlern und
Schwachstellen. Heute nennt das Template die eingebauten an keiner Stelle, und die
Sicherheits-Prüfliste wird nur von Hand abgegangen.

## Abnahme

- Die Definition of Done und `/task-done` nennen alle drei Prüfungen und wer wofür zuständig ist
- Reine Dokumentationsaufgaben sind ausgenommen
- Die Aufgabendatei hält fest, welche Prüfung lief und was aus jedem Befund wurde: behoben
  oder mit Grund stehen gelassen
- Fehlt eine eingebaute Prüfung in der Umgebung, steht das dort; ersatzweise wird
  `.claude/rules/security.md` abgegangen. Nie als gelaufen gemeldet, was nicht lief
- An einer echten Codeaufgabe vorgeführt

**Grenze:** Das ist eine flexible Leitplanke. Kein Skript kann nachweisen, dass eine Prüfung
ernsthaft durchgeführt wurde; sichtbar wird nur, ob sie festgehalten ist.

## Herkunft

[[Szenario]], Abschnitt „Was nicht passieren darf":

> Erstellter Code darf keine (bekannten oder offensichtlichen) Sicherheitslücken beinhalten

## Präzisierungen

- 2026-12-26: Der Auftraggeber hat den Preis gesehen und so vereinbart: alle drei Prüfungen bei
  **jeder** Codeaufgabe, ohne Größenschwelle, weil eine Schwelle zum Umgehen einlädt.

## Offene Fragen

- keine
