---
title: Starre Hooks versagen geschlossen
type: decision
status: accepted
tags: [topic/agents, stack/claude-code]
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-12-27
related: ["[[REQ-0011 Prüfbare Vorgaben werden durchgesetzt, nicht empfohlen]]", "[[ADR-0012 Durchsetzung an drei Ankerpunkten]]", "[[Kaputter Hook sperrt den Agenten aus]]"]
---

# ADR-0015 Starre Hooks versagen geschlossen

## Status

Angenommen, 2026-12-27. Den Preis hat der Auftraggeber gesehen und gewählt.

## Kontext

War `git_guard.py` oder `check_gate.py` kaputt, lief der Befehl durch, ohne dass es jemand
merkte. Claude Code bietet seit v2.1.295 `"onFailure": "block"`.

## Entscheidung

Zwei Schichten, weil keine allein reicht:

- **Im Skript:** Absturz sowie unlesbare oder unvollständige Eingabe enden mit Exit-Code 2. Wirkt in jeder Version
  und nennt die Ursache
- **In `settings.json`:** `onFailure` für alles, was das Skript nicht selbst merken kann:
  fehlender Interpreter, Syntaxfehler, Zeitüberschreitung

Gemessen in echten Sitzungen:

| Fall | v2.1.358 | v2.1.290 |
| --- | --- | --- |
| Hook gesund | läuft | läuft |
| Absturz im Skript | blockiert | blockiert |
| Syntaxfehler | blockiert | nicht gemessen |
| Interpreter fehlt | blockiert | nicht gemessen |
| Zeitüberschreitung | blockiert | nicht gemessen |
| `onFailure` allein, Skript stürzt ab | blockiert | **läuft durch** |

## Erwogene Alternativen

- **Offen lassen und auf `check_armed.py` vertrauen.** Verworfen: Der Nachweis gilt für den
  Moment des Bootstraps, nicht für die Sitzung drei Wochen später
- **Nur `onFailure`.** Verworfen: Alte Versionen ignorieren das Feld, und ein Hook, der seine
  Eingabe nicht lesen kann und still endet, gilt nicht als gescheitert
- **Auch die Prüfungen nach dem Schreiben.** Nicht Teil dieser Entscheidung: Dort ist die Datei
  schon geschrieben, Commit und CI prüfen erneut

## Folgen

- Fehlt `python3` oder ist ein Hook defekt, kann der Agent weder Befehle ausführen noch Dateien
  ändern. Reparieren muss der Mensch: [[Kaputter Hook sperrt den Agenten aus]]
- Ein Hook darf bei harmlosen Aufrufen nie abstürzen. Dabei gefunden: Die Eingabe wurde in der
  Kodierung des Systems gelesen, unter Windows wäre jeder Befehl mit `”` blockiert worden
- Ein Hook muss auch rechtzeitig fertig werden: Die Muster in `git_guard` brauchten für sehr
  lange Befehle mehr als 15 Sekunden. Sie suchen jetzt in linearer Zeit
- `check_armed.py` startet die Hooks über den Eintrag in `settings.json`. Vorher meldete es ARMED,
  obwohl der eingetragene Befehl gar nicht startete
