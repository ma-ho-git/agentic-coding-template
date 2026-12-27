---
title: Rote Prüfungen gehen vor dem Ende zurück an den Agenten
type: requirement
ebene: detail
kategorie: qualitaet
prioritaet: soll
stufe: Ideen aus spec-gates
quelle: Vorschlag des Agenten aus T-0052, Richtung bestätigt von Marcus (Auftraggeber) am 2026-12-27 — "[[Szenario]]"
nachweis: test
status: vereinbart
tasks: ["[[T-0055 Regelprüfung vor dem Ende einer Antwort]]"]
tags: [topic/requirements, topic/guardrails]
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-12-27
related: ["[[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]", "[[Spec Kit mit spec-gates im Vergleich]]", "[[REQ-0011 Prüfbare Vorgaben werden durchgesetzt, nicht empfohlen]]"]
---

# REQ-0031 Rote Prüfungen gehen vor dem Ende zurück an den Agenten

## Anforderung

Will der Agent seine Antwort beenden, während geänderte Dateien gegen eine starre Regel verstoßen, bekommt er
die Befunde einmal zurück und muss sie beheben oder benennen.

## Begründung

Dateien, die über Shell-Befehle entstehen, sehen die Schreib-Hooks nicht. Solche Verstöße fallen heute erst beim
Commit auf. Bis dahin kann der Agent „fertig“ melden, obwohl die Prüfung rot ist.

## Abnahme

- Geprüft werden nur die noch nicht eingecheckten Dateien, mit denselben Prüfungen wie beim Commit
- Bei Verstößen geht die Antwort **einmal** zurück, mit den Befunden. Beim zweiten Mal darf der Agent enden, damit
  niemand festhängt
- Hinweise der flexiblen Klasse halten nicht auf
- Ohne Änderungen oder ohne Verstöße merkt man nichts davon
- Höchstens 5 Sekunden bei 20 geänderten Dateien. Gemessen am 2026-12-27: 1,3 Sekunden bei 12 Dateien
- Stürzt die Prüfung ab, darf der Agent enden, mit sichtbarer Meldung. Der Commit prüft ohnehin noch einmal

**Bewusst nicht dabei:** die Testsuite. Beim testgetriebenen Arbeiten ist ein roter Test ein normaler
Zwischenstand, und der Agent muss auch dann eine Rückfrage stellen können.

## Herkunft

[[Szenario]], Abschnitt „Ergebnis“:

> Eine Regelverletzung wird abgelehnt, nicht bloß angemahnt.

Dass das auch am Ende einer Antwort geprüft wird, ist Vorschlag des Agenten.

## Präzisierungen

- 2026-12-27: Von Marcus (Auftraggeber) in dieser Fassung vereinbart

## Offene Fragen

- Für den Bau: Einmal zurückgeben passt in keine der beiden Klassen aus
  [[ADR-0006 Zwei Klassen von Leitplanken]]. Vor dem Code klären und festhalten
