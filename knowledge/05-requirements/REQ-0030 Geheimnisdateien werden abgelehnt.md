---
title: Geheimnisdateien werden abgelehnt
type: requirement
ebene: detail
kategorie: sicherheit
prioritaet: soll
stufe: Ideen aus spec-gates
quelle: Vorschlag des Agenten aus T-0052, Richtung bestätigt von Marcus (Auftraggeber) am 2026-12-27 — "[[Szenario]]"
nachweis: test
status: vereinbart
tasks: ["[[T-0054 Geheimnisdateien am Namen erkennen]]"]
tags: [topic/requirements, topic/guardrails]
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-12-27
related: ["[[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]", "[[Spec Kit mit spec-gates im Vergleich]]", "[[REQ-0009 Kein Code mit bekannten Sicherheitslücken]]"]
---

# REQ-0030 Geheimnisdateien werden abgelehnt

## Anforderung

Dateien, die ihrem Namen nach Geheimnisse enthalten, darf der Agent nicht anlegen oder ändern. Eingecheckt werden
dürfen sie von niemandem.

## Begründung

Heute erkennt das Template Geheimnisse nur am Inhalt. Ein Passwort ohne bekanntes Muster in einer `.env` fällt
nicht auf. Die Regel „keine `.env` einchecken“ steht nur als Text in `.claude/rules/security.md`. Was einmal in der
Git-Historie steht, bleibt dort, deshalb ist es eine starre Leitplanke.

## Abnahme

- Schreiben über Write und Edit wird abgelehnt für: `.env`, `.env.*`, private SSH-Schlüssel (`id_rsa`,
  `id_ed25519`, `id_ecdsa`), `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `credentials.json`,
  `.netrc`, `.pypirc`
- Vorlagen ohne echte Werte bleiben erlaubt: `.env.example`, `.env.sample`, `.env.template`
- Commit und CI lehnen dieselben Dateien ab, egal womit sie geschrieben wurden. Löschen bleibt möglich
- Die Meldung sagt, was stattdessen zu tun ist: Der Mensch legt die Datei selbst an, der Agent pflegt
  nur `.env.example`
- Ausnahmen lassen sich in `.claude/hooks/config.json` eintragen, etwa für ein öffentliches Testzertifikat. Der
  Eintrag nennt den Grund
- `check_armed.py` weist nach, dass die Sperre greift

**Grenze:** Schreibt der Agent die Datei über einen Shell-Befehl, fällt das erst beim Commit auf.

## Herkunft

[[Szenario]], Abschnitt „Was nicht passieren darf“:

> keine Geheimnisse im Repository

Dass schon das **Anlegen** der Datei abgelehnt wird, ist Vorschlag des Agenten.

## Präzisierungen

- 2026-12-27: Von Marcus (Auftraggeber) in dieser Fassung vereinbart

## Offene Fragen

- keine
