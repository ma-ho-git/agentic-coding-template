---
id: T-0052
title: Eigenbau gegen Spec Kit mit Erweiterungen neu abwägen
type: task
implements: ["[[REQ-0024 Vorhandene Lösungen werden vor dem Codieren geprüft]]"]
infrastruktur:
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
tags: [topic/requirements, topic/agents]
related: ["[[ADR-0010 Eigene Umsetzung statt Fremdbasis]]", "[[Spec-Driven-Development - was andere Projekte machen]]"]
---

# T-0052 Eigenbau gegen Spec Kit mit Erweiterungen neu abwägen

## Anforderung

REQ-0024: Kandidaten werden daran gemessen, welche Anforderungen sie schon erfüllen. Dieser Abgleich ist
für Spec Kit überholt, seit es Erweiterungen mit maschineller Durchsetzung gibt.

## Ziel

[[ADR-0010 Eigene Umsetzung statt Fremdbasis]] ist bestätigt oder durch einen neuen ADR abgelöst, auf dem
heutigen Stand statt dem vom August.

## Akzeptanzkriterien

- [x] `spec-gates` in einem Wegwerf-Verzeichnis ausprobiert, Quelltext der Hooks vorher gelesen.
      `workflow-gates` nur gelesen: Es verletzt die Randbedingungen und hätte echte GitHub-Issues angelegt
- [x] Je vereinbarter Anforderung festgehalten: erfüllt, teilweise, nicht
- [x] Wartung, Lizenz und Abhängigkeiten je Kandidat notiert
- [x] Mindestens drei Wege verglichen: Eigenbau behalten, einzelne Ideen übernehmen, auf Spec Kit aufsetzen
- [x] Der Auftraggeber hat entschieden, die Entscheidung steht in einem ADR:
      [[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]
- [x] [[Fremdlösungen]] zeigt den neuen Stand

## Kontext

- Auslöser: Bedingung unter „Revidieren wenn“ in [[ADR-0010 Eigene Umsetzung statt Fremdbasis]] erfüllt
- Befunde: [[Spec-Driven-Development - was andere Projekte machen]], Abschnitt „Durchsetzung bei anderen“
- Vorgabe des Auftraggebers: Die bisherige Basis bleibt erhalten, Neues kommt hinzu

## Agent

`claude-code` — Ausprobieren braucht Git, Hooks und eine Shell

## Abhängigkeiten

- keine

## Prüfung

Entfällt, solange kein Quellcode geändert wird.

## Notizen

- Ergebnis: [[Spec Kit mit spec-gates im Vergleich]], Entscheidung: [[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]
- Vom Quelltext wurden Hooks, Installation und Geheimnisprüfung gelesen, nicht alle 18 600 Zeilen
- Erste Kandidaten für eine Übernahme als Idee: ausführbare Abnahmekriterien je Aufgabe, dieselbe
  Prüfung mit derselben Regeldatei an allen drei Stellen
