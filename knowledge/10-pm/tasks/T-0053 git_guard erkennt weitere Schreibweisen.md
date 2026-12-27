---
id: T-0053
title: git_guard erkennt weitere Schreibweisen
type: task
implements: ["[[REQ-0010 Agenten gefährden weder das Projekt noch sein Umfeld]]"]
infrastruktur:
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
tags: [topic/guardrails, stack/python]
related: ["[[ADR-0017 Befehle zerlegen und Muster als zweites Netz behalten]]", "[[Spec Kit mit spec-gates im Vergleich]]", "[[ADR-0012 Durchsetzung an drei Ankerpunkten]]"]
---

# T-0053 git_guard erkennt weitere Schreibweisen

## Anforderung

REQ-0010: `git_guard` verweigert erzwungenen Push, Push auf den Standardbranch, harten Reset und Löschen
außerhalb des Projekts. Heute gilt das nur für die gängige Schreibweise.

## Ziel

Dieselbe Absicht wird in jeder üblichen Schreibweise abgelehnt.

## Akzeptanzkriterien

- [x] Commit-Prüfung überspringen: auch mit zusammengezogenen Kurzschaltern (`-nm`, `-anm`)
- [x] Erzwungener Push: auch `-fu`, `+zweig` und mit globalen Schaltern vor `push`
- [x] Push auf den Standardbranch: auch `HEAD:refs/heads/main`, `zweig:main`, `+main`
- [x] Harter Reset: auch mit `-C .` davor und mit dem Schalter am Ende
- [x] Verwerfen aller Änderungen: auch `checkout .`, `checkout -f`, `stash clear`
- [x] Löschen außerhalb des Projekts: auch mit getrennten Schaltern; dazu `.git` im Projekt
- [x] Entfernten Zweig löschen wird abgelehnt
- [x] Harmlose Befehle bleiben erlaubt: Push auf den eigenen Zweig, `restore` einer Datei, `rm -rf build`,
      Commit-Nachrichten, die solche Befehle nur erwähnen
- [x] Je Punkt ein Test, der vorher rot war
- [x] Lange Befehle bleiben deutlich unter der Zeitgrenze des Hooks
- [x] `check_armed.py` prüft den zusammengezogenen Schalter mit

## Kontext

- Gefunden beim Vergleich in [[Spec Kit mit spec-gates im Vergleich]], dort die Messtabelle
- Früherer Fehler derselben Art: [[git_guard verwechselt Erwähnung mit Gebrauch]]

## Agent

`claude-code` — Code mit Tests

## Abhängigkeiten

- keine

## Prüfung

2026-12-27. Die ersten beiden Prüfungen liefen über Commit `3888fe2`, die dritte über die korrigierte
Fassung `8ba1186`. Zu jedem behobenen Befund gibt es einen Test.

- **`code-reviewer`:** 8 Befunde, alle behoben. Vier Eingaben ließ die neue Fassung durch, die alte nicht,
  zum Beispiel nach einem Apostroph in der Commit-Nachricht. Dazu eine Laufzeit, die mit der Zahl der
  Heredocs quadratisch wuchs, und die veraltete Fehlernotiz
- **`/code-review`:** 16 Befunde, behoben bis auf einen Teilpunkt (unten), vieles deckungsgleich mit oben. Folge: Die alten Muster
  laufen als zweites Netz weiter
- **`/security-review`:** Prüfung als Unteragent mit demselben Ziel, 4 Befunde, alle behoben. Der schwerste
  stammte aus der ersten Korrektur: Eine Zeile mit vielen Punkten brachte den Hook über die Zeitgrenze
- Die letzte Korrektur bekam keine eigene dritte Runde. Stattdessen verglichen: 36.000 zufällige Befehle
  mit dem, was eine echte Bash an Attrappen von `git` und `rm` übergibt. Ein Unterschied, harmlos

Bewusst offen gelassen:

- Befehle, die erst beim Ausführen entstehen: [[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]]
- `find` außerhalb des Projekts, das seine Treffer über eine Pipe an `xargs rm -rf` gibt. Mit `-exec`
  wird es erkannt
- Alles verwerfen, wenn der Projektordner als ausgeschriebener absoluter Pfad angegeben ist

## Notizen

- Ein weiterer regulärer Ausdruck je Schreibweise läuft den Schreibweisen hinterher. Erst prüfen, ob den Befehl
  in Wörter zu zerlegen (`shlex`) einfacher ist
- Ergebnis: `shlex` kennt weder Heredocs noch `$(…)`. Deshalb ein eigener Zerleger:
  [[ADR-0017 Befehle zerlegen und Muster als zweites Netz behalten]]
