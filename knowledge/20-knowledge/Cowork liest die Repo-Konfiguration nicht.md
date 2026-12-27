---
title: Cowork liest die Repo-Konfiguration nicht
type: knowledge
tags: [topic/agents, stack/cowork, stack/claude-code]
status: active
created: 2026-08-19
updated: 2026-12-27
review_after: 2027-03-27
related: ["[[Konfigurationsebenen von Claude Code]]", "[[ADR-0004 Cowork über ein leichtes Paket anbinden]]", "[[00-index]]"]
---

# Cowork liest die Repo-Konfiguration nicht

## Kurz

Zentrale Einschränkung für jedes Template, das beide Agenten steuern will:
Cowork lädt **keine** `.claude/`-Konfiguration aus einem geklonten Repository.

## Kernpunkte

| | Claude Code lokal | Claude Code Cloud-Session | Cowork |
| --- | --- | --- | --- |
| `CLAUDE.md` aus dem Repo | ja | ja | nicht dokumentiert |
| `.claude/rules/` | ja | ja | nein |
| `.claude/skills/` | ja | ja (aus dem geklonten Repo) | **nein** |
| `.claude/agents/` | ja | ja | nein |
| Hooks aus `.claude/settings.json` | ja | nur bei genau einem Repo, nie in Projekt-Threads | nein |
| Skills aus dem claude.ai-Konto | ja, ab v2.1.273 bei Anmeldung mit dem Konto | ja | **ja**, beim Sessionstart synchronisiert |

- Cowork-Sessions laden ausschließlich die Skills, die im **claude.ai-Konto** aktiviert sind
  (Verwaltung: https://claude.ai/customize/skills/yours)
- Belegt ist für Cowork nur das Verhalten der Skills. Die übrigen „nein“ der Spalte sind daraus
  abgeleitet, die Doku nennt sie nicht ausdrücklich
- Cowork organisiert Kontext über **Projekte**: Instructions, verknüpfter Ordner, Memory
- Neue Cowork-Projekte liegen im **claude.ai-Konto** und sind auf allen Geräten da. Ordner und
  Dateien bleiben auf dem Rechner, der verknüpfte Repo-Ordner braucht also Claude Desktop
- In Claude Code gibt es diese klassischen Projekte nicht. Die neue Projektform (Beta) gibt es dort,
  ihre Threads laden aber keine Hooks aus dem Repo

> Korrigiert am 2026-12-27: Projekte galten hier als desktop-lokal ohne Abgleich, Konto-Skills als
> auf Cowork beschränkt, Hooks in Cloud-Sitzungen als immer aktiv. Alle drei Angaben sind überholt

## Folgen für dieses Template

- Regeln, Hooks und Subagenten im Repo wirken **nur** in Claude Code
- Seit Konto-Skills auch in Claude Code laden: Die hochgeladenen Pakete aus `cowork/` erscheinen dort
  zusätzlich zu den Repo-Skills
- Codearbeit gehört deshalb nach Claude Code — dort greifen die Prüfungen
- Cowork übernimmt Recherche, Dokumente und Material von außerhalb des Repos
- Für Cowork existiert `cowork/` mit Instructions-Text und hochladbaren Skills

## Quellen

- https://code.claude.com/docs/en/skills — Abschnitte "Skills in Cowork and cloud sessions" und "Where synced skills load", abgerufen 2026-12-27
- https://code.claude.com/docs/en/cloud-environments — "What carries over from your setup", abgerufen 2026-12-27
- https://support.claude.com/en/articles/14116274-organize-your-tasks-with-projects-in-claude-cowork — abgerufen 2026-12-27
