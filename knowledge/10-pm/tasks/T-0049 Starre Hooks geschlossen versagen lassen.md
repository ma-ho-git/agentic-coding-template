---
id: T-0049
title: Starre Hooks geschlossen versagen lassen
type: task
implements: ["[[REQ-0011 Prüfbare Vorgaben werden durchgesetzt, nicht empfohlen]]"]
infrastruktur: 
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
tags: [topic/agents, stack/claude-code]
related: ["[[Umgebungs-Manifest]]"]
---

# T-0049 Starre Hooks geschlossen versagen lassen

## Ziel

Stürzt `git_guard.py` oder `check_gate.py` ab, fehlt oder braucht zu lange, wird der Aufruf
abgelehnt statt durchgelassen.

## Akzeptanzkriterien

- [x] Entscheidung des Auftraggebers zum Preis liegt vor (siehe Kontext)
- [x] Beide `PreToolUse`-Hooks tragen `"onFailure": "block"`, ein Test prüft das in `settings.json`
- [x] In einer echten Sitzung vorgeführt: absichtlich kaputter Hook, der Befehl läuft nicht
- [x] Verhalten auf Claude Code vor v2.1.295 geklärt und dokumentiert
- [x] `guardrails.md` und [[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]] angepasst

## Kontext

- Heute gilt: Hook kaputt, Befehl läuft. Seit v2.1.295 gibt es dafür einen Schalter
- **Preis:** Fehlt `python3` oder ist ein Hook defekt, kann der Agent weder Bash noch Write
  und Edit benutzen, also auch den Hook nicht reparieren. Das muss dann der Mensch tun
- Quelle: https://code.claude.com/docs/en/hooks , Abschnitt "Block the action when a hook fails"

## Agent

`claude-code` — Repo-Konfiguration, Hooks und Tests.

## Abhängigkeiten

- keine

## Prüfung

2026-12-27, Umfang: Commit `b5bdd2b`.

- **`code-reviewer`:** gelaufen. Behoben: Reparaturanleitung, `check_armed.py` prüfte nicht den
  eingetragenen Befehl, unvollständige Eingabe passierte, stille Prüfungen nach dem Schreiben,
  Zeitgrenze bei sehr langen Befehlen
- **`/security-review`:** Prüfung als Unteragent mit demselben Auftrag, keine Schwachstelle ab
  Konfidenz 8
- **`/code-review`:** gelaufen, 6 Befunde angezeigt, alle behoben
- Umbau der Muster in `git_guard` gegen die alte Fassung verglichen: 400.000 zufällige Befehle,
  keine Abweichung
