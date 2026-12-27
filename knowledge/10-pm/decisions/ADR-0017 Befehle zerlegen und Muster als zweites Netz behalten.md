---
title: Befehle zerlegen und Muster als zweites Netz behalten
type: decision
status: accepted
tags: [topic/guardrails, stack/python]
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-12-27
related: ["[[REQ-0010 Agenten gefährden weder das Projekt noch sein Umfeld]]", "[[T-0053 git_guard erkennt weitere Schreibweisen]]", "[[git_guard verwechselt Erwähnung mit Gebrauch]]"]
---

# ADR-0017 Befehle zerlegen und Muster als zweites Netz behalten

## Status

Angenommen, 2026-12-27. Technische Entscheidung innerhalb von T-0053.

## Kontext

`git_guard` suchte mit einem Muster je Befehl im Text. Zusammengezogene Schalter, globale Schalter
vor dem Unterbefehl und andere Schreibweisen des Ziels liefen daran vorbei, darunter die kurze Form,
die die Commit-Prüfung überspringt.

## Entscheidung

Zwei Netze hintereinander:

1. **Zerlegen:** `_shell.py` teilt den Befehl in Wörter wie die Shell, `_commands.py` beurteilt je
   Unterbefehl von git die Schalter (`_options.py`) und Ziele, dazu `rm`
2. **Muster:** Die alten Muster laufen danach über den Rohtext, ohne die Commit-Nachrichten

Commit-Nachrichten sind ausgenommen, aber nur wenn git selbst das Programm ist, das sie bekommt.

## Erwogene Alternativen

- **Mehr Muster.** Verworfen: läuft jeder neuen Schreibweise hinterher
- **`shlex` aus der Standardbibliothek.** Verworfen: kennt weder Heredocs noch `$(…)`, Backticks oder
  mehrere Befehle in einer Zeile
- **Nur zerlegen, Muster streichen.** So war die erste Fassung. Verworfen nach den Prüfungen: Jede falsch
  gelesene Quotierung ließ Befehle durch, die vorher abgelehnt wurden

## Folgen

- Eine falsch gelesene Quotierung öffnet nichts mehr, was die Muster schon kannten. Einzige Ausnahme ist das
  Ende einer Commit-Nachricht: Wird es zu spät erkannt, fehlt auch den Mustern der Text dahinter
- Commit-Nachrichten dürfen gesperrte Befehle nennen. Andere Texte in Heredocs werden weiter abgelehnt
- Mehr Code als vorher, rund 530 Zeilen in drei Dateien
- Weiter unerkannt bleiben Befehle, die erst beim Ausführen entstehen:
  [[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]]
