---
title: Register der Subagenten-Entscheidungen
aliases: ["Register der Subagenten-Entscheidungen"]
type: knowledge
tags: [topic/agents, topic/meta]
status: active
created: 2026-08-19
updated: 2026-08-20
review_after: 2027-02-19
related: ["[[Konventionen der Wissensdatenbank]]", "[[00-index]]"]
---

# Register der Subagenten-Entscheidungen

## Kurz

Jede Kosten-/Nutzenprüfung vor einem Subagenten-Einsatz landet hier — mit Ergebnis.
Vor einer neuen Prüfung **zuerst hier nachsehen**: eine dokumentierte positive Entscheidung
für dieselbe Aufgabenart reicht als Grundlage, es muss nicht neu hergeleitet werden.

Prüfkriterien: `.claude/rules/agent-conduct.md`.

## Register

| Datum | Aufgabenart | Agent | Entscheidung | Begründung | Ergebnis |
| --- | --- | --- | --- | --- | --- |
| 2026-08-19 | Recherche zu externer Doku (mehrere Quellen, große Seiten) | `researcher` | ja | Rohtext der Doku-Seiten würde den Hauptkontext füllen; Antwort ist kompakt und prüfbar | offen |
| 2026-08-19 | Regeldateien und Hooks im Template schreiben | — | nein | Erfordert den vollen Gesprächskontext und iterative Abstimmung mit dem Nutzer | inline erledigt, richtig so |
| 2026-08-19 | Review einer Änderung gegen die Projektregeln | `code-reviewer` | ja | Eigener Kontext erzwingt frischen Blick; Ergebnis ist ohne Nacharbeit prüfbar | offen |
| 2026-08-20 | Suche nach bestehenden Lösungen (`/solution-scan`) | `researcher` | ja | Viele abgerufene Projektseiten füllen sonst den Hauptkontext; das Ergebnis ist je Kandidat gegen die REQ-IDs prüfbar. **Die Bewertung bleibt beim Hauptagenten** — delegiert wird das Abrufen, nicht das Urteil | offen |
| 2026-12-26 | Recherche zu externer Doku: Hook-Ereignisse und eingebaute Befehle | `web-fetch` | ja | Gleiche Art wie der Eintrag vom 2026-08-19 | gelohnt: falsche Annahme zum Hook-Ereignis vor dem Bauen gefunden; Teile nur als Zusammenfassung belegt |
| 2026-12-26 | Prüfung vor dem Abschluss: Projektregeln und Sicherheit | `code-reviewer`, `general-purpose` | ja | Seit REQ-0029 vorgeschrieben; frischer Blick auf eigenen Code | gelohnt: beide fanden unabhängig dieselbe Lücke in `git_guard`; zusammen rund 210.000 Token |
| 2026-12-27 | Prüfung vor dem Abschluss von T-0049 | `code-reviewer`, `general-purpose` | ja | Gleiche Art wie der Eintrag vom 2026-12-26 | gelohnt: `code-reviewer` fand eine unbrauchbare Reparaturanleitung und einen Nachweis, der das Falsche prüfte; Sicherheitsprüfung ohne Befund; zusammen rund 200.000 Token |
| 2026-12-27 | Prüfung vor dem Abschluss von T-0050 | `code-reviewer`, `general-purpose` | ja | Gleiche Art wie der Eintrag vom 2026-12-26 | gelohnt: `code-reviewer` fand einen Bruch unter Python 3.9 und Tests, die fast nichts abfingen; Sicherheitsprüfung ohne Befund; zusammen rund 200.000 Token |
| 2026-12-27 | Prüfung vor dem Abschluss von T-0053 | `code-reviewer`, `general-purpose` | ja | Gleiche Art wie der Eintrag vom 2026-12-26 | gelohnt: beide fanden Befehle, die die neue Fassung durchließ und die alte nicht, dazu Laufzeitfehler; zusammen rund 250.000 Token |
| 2026-12-27 | Prüfung vor dem Abschluss von T-0054 | `code-reviewer`, `general-purpose` | ja | Gleiche Art wie der Eintrag vom 2026-12-26 | gelohnt: beide fanden denselben Weg an Commit und CI vorbei, dazu die zu enge CI-Prüfung neuer Branches; zusammen rund 210.000 Token |

## Daumenregeln (aus den bisherigen Fällen)

- **Ja** bei: breiten Suchen, Doku-Recherche, Review, unabhängigen Prüfungen
- **Nein** bei: Änderungen an denselben Dateien, allem was den Gesprächsverlauf braucht,
  Aufgaben unter etwa fünf Minuten Eigenaufwand
- **Nie** als Ausweichmanöver vor einem schwierigen Problem
