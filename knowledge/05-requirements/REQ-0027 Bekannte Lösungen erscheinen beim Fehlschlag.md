---
title: Bekannte Lösungen erscheinen beim Fehlschlag
type: requirement
ebene: detail
kategorie: funktional
prioritaet: muss
stufe: Wissensabruf und Prüfung
quelle: Vorschlag des Agenten vom 2026-10-02 auf Nachfrage von Marcus (Auftraggeber), beauftragt am 2026-12-26 — "[[Szenario]]"
nachweis: test
status: vereinbart
tasks: ["[[T-0045 Notiz beim Fehlschlag einspielen]]"]
tags: [topic/requirements, topic/agents]
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-12-26
related: ["[[Rahmen und Startgate]]", "[[REQ-0003 Projektwissen wird eigenständig dokumentiert]]", "[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag

## Anforderung

Scheitert ein Bash-Befehl mit einer Fehlermeldung, zu der eine Troubleshooting-Notiz
existiert, muss der Agent den Hinweis auf diese Notiz und ihre Lösung unaufgefordert erhalten.

## Begründung

Die Wissensdatenbank wird beschrieben, aber von keinem Mechanismus gelesen. Drei der sechs
Troubleshooting-Notizen halten Probleme fest, die mehrfach auftraten; beim Wikilink-Umbruch
ausdrücklich noch einmal, **nachdem** die Notiz geschrieben war.

## Abnahme

- Vier Fälle liefern jeweils genau die passende Notiz: abgebrochenes Python-Heredoc,
  umgebrochener Wikilink, verweigerter Push am Git-Proxy, Ablehnung durch `git_guard`
- Der Hinweis kommt auch, wenn eine Pipe den Exit-Code verschluckt (`… | tail` meldet 0)
- **Kein** Hinweis bei fremden Fehlern (fehlende Datei, gewöhnlicher Testfehlschlag,
  einfaches `403`) und keiner, wenn der Befehl nur die Notizen selbst ausgibt
- Höchstens zwei Notizen je Fehlschlag, als `[FLEXIBLE]` gekennzeichnet; blockiert nie
- Abgelöste Notizen (`status: deprecated`) erscheinen nicht
- Fehlt der Vault oder ist eine Notiz unlesbar, bleibt der Hinweis aus und der Befehl läuft
  normal weiter
- Bei 200 Notizen unter einer Sekunde, nur Python-Standardbibliothek
- Jede Troubleshooting-Notiz führt den Text, an dem sie erkannt wird; `check_vault.py` warnt,
  wenn er fehlt
- Einmal in einer echten Sitzung vorgeführt, nicht nur im Test

## Herkunft

[[Szenario]], Abschnitt „Was schiefgehen kann":

> Dasselbe Problem wird zweimal gelöst, weil die erste Lösung nirgends steht.

Das Szenario nennt die **fehlende** Lösung. Dass auch eine vorhandene, aber nicht gefundene
Lösung darunter fällt, ist Auslegung des Agenten.

## Präzisierungen

- 2026-12-26: Manche Probleme haben keine Fehlermeldung (`matches_any() exemption` ließ still
  zu viel durch). Dann steht im Feld ausdrücklich eine leere Liste; `check_vault.py` warnt nur,
  wenn das Feld fehlt oder unbrauchbar ist
- 2026-12-26: Bei Ablehnungen durch `git_guard` erscheint die Notiz nur, wenn ein Heredoc
  beteiligt ist. Sie erklärt, wie man gesperrte Texte zerlegt; bei einem echten Force-Push
  wäre das eine Anleitung zum Umgehen

## Offene Fragen

- keine
