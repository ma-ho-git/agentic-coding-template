---
title: Hook-Ereignisse bei fehlgeschlagenen Befehlen
type: knowledge
tags: [topic/agents, stack/claude-code]
status: active
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-03-26
related: ["[[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]]", "[[REQ-0027 Bekannte Lösungen erscheinen beim Fehlschlag]]"]
---

# Hook-Ereignisse bei fehlgeschlagenen Befehlen

## Kurz

Welches Hook-Ereignis einen gescheiterten Bash-Befehl sieht. Nötig, sobald ein Hook auf
Fehler reagieren soll.

## Kernpunkte

- `PostToolUse` feuert nur nach **erfolgreichem** Aufruf, `PostToolUseFailure` nach gescheitertem
- `PostToolUseFailure` liefert `tool_name`, `tool_input`, `error`, `is_interrupt` und kann
  `additionalContext` zurückgeben
- Eine Ablehnung durch `PreToolUse` löst `PostToolUseFailure` **nicht** aus. Ein Hinweis dazu
  muss in die Begründung der Ablehnung selbst; die sieht der Agent
- Eine Pipe verschluckt den Exit-Code: `befehl | tail` meldet 0, das Ergebnis läuft dann über
  `PostToolUse`. Lokal nachgestellt am 2026-12-26
- Wer Fehlschläge vollständig sehen will, braucht also **beide** Ereignisse

## Belastbarkeit

Die Trennung der beiden Ereignisse steht wörtlich in der Doku. Die Feldnamen und das Verhalten
bei Ablehnung stammen aus einer Zusammenfassung der Seite und sind **noch nicht** in einer
echten Sitzung nachgewiesen.

## Quellen

- https://code.claude.com/docs/en/hooks — abgerufen 2026-12-26
- https://code.claude.com/docs/en/commands — abgerufen 2026-12-26
