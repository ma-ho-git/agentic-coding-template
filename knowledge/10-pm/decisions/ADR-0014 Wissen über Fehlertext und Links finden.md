---
title: Wissen über Fehlertext und Links finden
type: decision
status: accepted
tags: [topic/agents, topic/meta]
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-12-26
related: ["[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]]", "[[REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen]]", "[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# ADR-0014 Wissen über Fehlertext und Links finden

## Status

Angenommen, 2026-12-26.

## Kontext

Die Wissensdatenbank wurde beschrieben, aber von keinem Mechanismus gelesen. Drei von sechs
notierten Problemen traten trotzdem erneut auf. Gefragt war, ob Retrieval-Augmented Generation
das löst.

## Entscheidung

Abruf über **exakten Text und vorhandene Verlinkung**, ohne Index und ohne Ähnlichkeitssuche:

- **Beim Fehlschlag:** Jede Troubleshooting-Notiz nennt in `error_text` selbst, woran sie
  erkannt wird. Ein Hook vergleicht das mit der Ausgabe
- **Beim Aufgabenbeginn:** Links der Aufgabe, ihrer Anforderung, Rückverweise auf die
  Anforderung, zuletzt gemeinsam genannte Dateien

## Erwogene Alternativen

- **Embeddings mit Vektorspeicher.** Verworfen: neue Abhängigkeiten, ein Index, der unbemerkt
  veraltet, und Treffer, die niemand nachrechnen kann. Bei rund 30 abrufbaren Notizen lohnt
  der Aufwand nicht
- **Suchtext aus dem Abschnitt „Symptom" ableiten.** Verworfen: Dort stehen Pfade, Platzhalter
  und Zeilennummern. Welcher Teil unveränderlich ist, weiß nur, wer die Notiz schreibt
- **Themen-Tags für den Aufgabenbeginn.** Gemessen und verworfen: im Median 18 von 28 Notizen
  je Aufgabe, über Links 2

## Folgen

- Eine Notiz ohne `error_text` wird beim Fehlschlag nicht gefunden. `check_vault.py` warnt
- Ein zu allgemeiner Text erzeugt falsche Hinweise. Schon beim ersten echten Auslösen passiert:
  `broken wikilink` traf auch einen Link auf eine schlicht fehlende Notiz. Behoben an der
  Quelle, der Prüfer unterscheidet beide Fälle jetzt in der Meldung
- `git_guard` trägt den Hinweis selbst, weil eine Ablehnung kein Folgeereignis auslöst. Der
  Abruf läuft dort in einem eigenen Prozess mit drei Sekunden Zeitlimit. Eine Ausnahme abzufangen
  genügte nicht: Ein Abruf, der hängt, überlebt das Zeitlimit des Hooks, und dann gibt es keine
  Ablehnung mehr. Gefunden durch die Prüfungen aus [[T-0047 Eingebaute Prüfungen in den Abschluss aufnehmen]]
- Neu bewerten, wenn der Vault mehrere hundert Notizen hat oder passende Notizen erkennbar
  nicht gefunden werden
