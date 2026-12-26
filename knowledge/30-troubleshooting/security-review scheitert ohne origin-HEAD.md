---
title: security-review scheitert ohne origin-HEAD
type: troubleshooting
tags: [topic/agents, stack/claude-code]
status: active
created: 2026-12-26
updated: 2026-12-26
review_after: 2027-03-26
occurrences: 1
error_text: ["ambiguous argument 'origin/HEAD"]
related: ["[[T-0047 Eingebaute Prüfungen in den Abschluss aufnehmen]]", "[[00-index]]"]
---

# /security-review scheitert ohne origin/HEAD

## Kurz

Die eingebaute Prüfung vergleicht mit `origin/HEAD`. Fehlt diese lokale Referenz, bricht sie ab,
bevor sie etwas geprüft hat.

## Symptom

```
fatal: ambiguous argument 'origin/HEAD...': unknown revision or path not in the working tree.
```

## Kontext

- Claude Code 2.1.358, Cloud-Sitzung. Dort fehlte die Referenz im geklonten Repo

## Ursache

`origin/HEAD` zeigt auf den Hauptzweig des Remotes und ist rein lokal. Nicht jeder Weg, ein Repo
anzulegen, setzt sie.

## Lösung

```bash
git remote set-head origin main
```

Danach die Prüfung neu starten. Ändert nur eine lokale Referenz, nichts auf dem Server.

## Sackgassen

- keine

## Vorbeugung

- Den Abbruch nicht als gelaufene Prüfung eintragen
