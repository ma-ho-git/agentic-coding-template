---
id: T-0045
title: Notiz beim Fehlschlag einspielen
type: task
implements: ["[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]]"]
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished: 2026-12-27
tags: [topic/agents, stack/claude-code]
related: ["[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# T-0045 Notiz beim Fehlschlag einspielen

## Anforderung

[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]], vollständig.

## Ziel

Ein gescheiterter Befehl bringt die passende Troubleshooting-Notiz mit, ohne dass jemand sucht.

## Akzeptanzkriterien

- [x] Hook an `PostToolUse` und `PostToolUseFailure` für Bash; Ablehnungen über `git_guard`
- [x] Vier Positivfälle und die Negativfälle der Anforderung getestet
- [x] Ein Fehler beim Notizabruf hebt nie eine Ablehnung von `git_guard` auf
- [x] `check_vault.py` warnt bei Notizen ohne Fehlertext
- [x] In einer echten Sitzung vorgeführt

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Prüfung

Gelaufen am 2026-12-26 über den gemeinsamen Diff von T-0045, T-0046 und T-0047.

- `code-reviewer`: gelaufen
- `/code-review`: gelaufen
- `/security-review`: im ersten Anlauf gescheitert, `origin/HEAD` fehlte
  ([[security-review scheitert ohne origin-HEAD]]), danach gelaufen. Statt einer eigenen
  Gegenprüfung des Befunds wurde er nachgestellt

Behoben, jeweils mit Test:

- Eine blockierende Datei im Notizordner verhinderte die Ablehnung durch `git_guard`. Der Abruf
  läuft jetzt in einem eigenen Prozess mit Zeitlimit und liest nur gewöhnliche Dateien
- Auch wirklich ausgeführte Befehle bekamen die Anleitung zum Zerlegen gesperrter Texte. Jetzt
  nur noch, wenn der Text allein in einem zitierten Heredoc steht, das keine Shell liest
- `error_text` als mehrzeilige Liste, wie Obsidian sie schreibt, wurde nicht gelesen
- Hinweise erschienen beim bloßen Ausgeben von Notizteilen und Quelltext
- Die Cowork-Fassung von `kb-capture` kannte `error_text` nicht
- `guardrails.md` nannte eine veraltete Zahl scharfer Leitplanken

Bei der Korrektur selbst gefunden: Das erste Muster zur Heredoc-Erkennung brauchte bei langen
Befehlen über zwölf Sekunden und hätte dieselbe Lücke neu geöffnet. Ersetzt durch einen
Durchlauf Zeile für Zeile.

## Abhängigkeiten

- keine
