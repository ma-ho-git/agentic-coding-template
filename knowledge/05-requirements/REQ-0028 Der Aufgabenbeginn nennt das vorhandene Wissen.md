---
title: Der Aufgabenbeginn nennt das vorhandene Wissen
type: requirement
ebene: detail
kategorie: funktional
prioritaet: soll
stufe: Wissensabruf und Prüfung
quelle: Vorschlag des Agenten vom 2026-10-02 auf Nachfrage von Marcus (Auftraggeber), beauftragt am 2026-12-26
nachweis: test
status: vereinbart
tasks: ["[[T-0046 Wissen zur Aufgabe auflisten]]"]
tags: [topic/requirements, topic/agents]
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-12-26
related: ["[[Rahmen und Startgate]]", "[[REQ-0004 Dokumentation ist für Mensch und Agent nutzbar]]", "[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]]"]
---

# REQ-0028 Der Aufgabenbeginn nennt das vorhandene Wissen

## Anforderung

Beim Beginn einer Aufgabe muss eine kurze Liste der dazu vorhandenen Notizen und
Entscheidungen erscheinen, jeweils mit dem Grund, warum sie zur Aufgabe gehört.

## Begründung

`/task-next` prüft heute Bereitschaft und Zuständigkeit, verweist aber auf kein Wissen. Ob
eine frühere Entscheidung zur Aufgabe existiert, hängt davon ab, ob jemand daran denkt.

## Abnahme

- Ein Befehl liefert zu einer Aufgaben-ID höchstens fünf Einträge mit Titel, Pfad und Grund
- Gründe in dieser Reihenfolge: in der Aufgabe verlinkt, in ihrer Anforderung verlinkt,
  verweist selbst auf die Anforderung, erwähnt eine in der Aufgabe genannte Datei
- Ein gemeinsames Themen-Tag allein genügt **nicht**: gemessen an den 43 vorhandenen Aufgaben
  träfe es im Median 18 von 28 Notizen, die Verlinkung dagegen 2
- Wird gekürzt, steht die Zahl der weggelassenen Einträge dabei
- Keine Treffer: das wird ausdrücklich gesagt. Unbekannte Aufgabe: Fehler, kein leeres Ergebnis
- Abgelöste Notizen erscheinen nicht
- `/task-next` ruft den Befehl auf und nennt das Ergebnis vor dem ersten Test

## Präzisierungen

- 2026-12-26: Eine Datei, die mehr als fünf Notizen nennen, zählt nicht als Grund. Sie wird mit
  der Zahl der Notizen genannt, statt still wegzufallen

## Offene Fragen

- keine
