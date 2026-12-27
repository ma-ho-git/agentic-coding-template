---
id: T-0053
title: git_guard erkennt weitere Schreibweisen
type: task
implements: ["[[REQ-0010 Agenten gefährden weder das Projekt noch sein Umfeld]]"]
infrastruktur:
status: doing
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished:
tags: [topic/guardrails, stack/python]
related: ["[[Spec Kit mit spec-gates im Vergleich]]", "[[ADR-0012 Durchsetzung an drei Ankerpunkten]]"]
---

# T-0053 git_guard erkennt weitere Schreibweisen

## Anforderung

REQ-0010: `git_guard` verweigert erzwungenen Push, Push auf den Standardbranch, harten Reset und Löschen
außerhalb des Projekts. Heute gilt das nur für die gängige Schreibweise.

## Ziel

Dieselbe Absicht wird in jeder üblichen Schreibweise abgelehnt.

## Akzeptanzkriterien

- [ ] Commit-Prüfung überspringen: auch mit zusammengezogenen Kurzschaltern (`-nm`, `-anm`)
- [ ] Erzwungener Push: auch `-fu`, `+zweig` und mit globalen Schaltern vor `push`
- [ ] Push auf den Standardbranch: auch `HEAD:refs/heads/main`, `zweig:main`, `+main`
- [ ] Harter Reset: auch mit `-C .` davor und mit dem Schalter am Ende
- [ ] Verwerfen aller Änderungen: auch `checkout .`, `checkout -f`, `stash clear`
- [ ] Löschen außerhalb des Projekts: auch mit getrennten Schaltern; dazu `.git` im Projekt
- [ ] Entfernten Zweig löschen wird abgelehnt
- [ ] Harmlose Befehle bleiben erlaubt: Push auf den eigenen Zweig, `restore` einer Datei, `rm -rf build`,
      Commit-Nachrichten, die solche Befehle nur erwähnen
- [ ] Je Punkt ein Test, der vorher rot war
- [ ] Lange Befehle bleiben deutlich unter der Zeitgrenze des Hooks
- [ ] `check_armed.py` prüft den zusammengezogenen Schalter mit

## Kontext

- Gefunden beim Vergleich in [[Spec Kit mit spec-gates im Vergleich]], dort die Messtabelle
- Früherer Fehler derselben Art: [[git_guard verwechselt Erwähnung mit Gebrauch]]

## Agent

`claude-code` — Code mit Tests

## Abhängigkeiten

- keine

## Prüfung

- `code-reviewer`:
- `/code-review`:
- `/security-review`:

## Notizen

- Ein weiterer regulärer Ausdruck je Schreibweise läuft den Schreibweisen hinterher. Erst prüfen, ob den Befehl
  in Wörter zu zerlegen (`shlex`) einfacher ist
