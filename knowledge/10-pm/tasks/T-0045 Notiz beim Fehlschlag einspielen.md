---
id: T-0045
title: Notiz beim Fehlschlag einspielen
type: task
implements: ["[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]]"]
status: review
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished:
tags: [topic/agents, stack/claude-code]
related: ["[[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]"]
---

# T-0045 Notiz beim Fehlschlag einspielen

## Anforderung

[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]], vollständig.

## Ziel

Ein gescheiterter Befehl bringt die passende Troubleshooting-Notiz mit, ohne dass jemand sucht.

## Akzeptanzkriterien

- [ ] Hook an `PostToolUse` und `PostToolUseFailure` für Bash; Ablehnungen über `git_guard`
- [ ] Vier Positivfälle und die Negativfälle der Anforderung getestet
- [ ] Ein Fehler beim Notizabruf hebt nie eine Ablehnung von `git_guard` auf
- [ ] `check_vault.py` warnt bei Notizen ohne Fehlertext
- [ ] In einer echten Sitzung vorgeführt

## Kontext

- [[Hook-Ereignisse bei fehlgeschlagenen Befehlen]]
- [[ADR-0014 Wissen über Fehlertext und Links finden]]

## Agent

`claude-code` — Code, Hooks und Tests.

## Abhängigkeiten

- keine
