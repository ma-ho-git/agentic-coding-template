---
title: Umgebungs-Manifest
aliases: ["Umgebungs-Manifest"]
type: knowledge
tags: [topic/meta, stack/claude-code]
status: active
created: 2026-08-19
updated: 2026-12-27
review_after: 2027-01-26
related: ["[[00-index]]", "[[SessionStart meldet BOOTSTRAP REQUIRED trotz aktuellem Manifest]]"]
---

# Umgebungs-Manifest

## Kurz

Alle externen Annahmen, auf denen dieses Template beruht — mit Prüfdatum und Quelle.
`/bootstrap` arbeitet diese Liste ab. Einträge älter als 30 Tage gelten als ungeprüft.

Feldbedeutung: `verified` = Datum der letzten Prüfung gegen die Quelle.
`state` = `ok` (unverändert), `changed` (angepasst), `unknown` (nicht prüfbar).

---

## Claude Code — Konfigurationsebenen

- **assumption:** `CLAUDE.md` im Repo-Root oder `.claude/CLAUDE.md`; Regeln in `.claude/rules/*.md`
  mit optionalem `paths:`-Frontmatter; Skills in `.claude/skills/<name>/SKILL.md`;
  Subagenten in `.claude/agents/*.md`
- **verified:** 2026-12-27
- **state:** ok
- **source:** https://code.claude.com/docs/en/memory , https://code.claude.com/docs/en/skills
- **action:** Neu und ohne Folge für uns: Claude Code liest auch `AGENTS.md`, aber nur, wenn
  es keine `CLAUDE.md` gibt

## Claude Code — CLAUDE.md ist keine harte Durchsetzung

- **assumption:** Anweisungen in `CLAUDE.md` beeinflussen das Verhalten, garantieren es nicht.
  Verbindliche Regeln gehören in Hooks.
- **verified:** 2026-12-27
- **state:** ok
- **source:** https://code.claude.com/docs/en/memory
- **action:** Prüfbare Vorgaben liegen in `.claude/hooks/`

## Claude Code — Hook-Events und Payload

- **assumption:** Events `SessionStart`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure` existieren;
  Konfiguration in `.claude/settings.json` unter `hooks`; Payload auf stdin mit
  `tool_input.file_path` bzw. `tool_input.command`, bei Fehlschlag `error`; Exit-Code 2 blockiert;
  JSON-Antwort mit `hookSpecificOutput.permissionDecision` bzw. `.additionalContext`.
  Ein abgestürzter oder zu langsamer Hook blockiert **nicht**, solange `onFailure` fehlt
- **verified:** 2026-12-27
- **state:** changed
- **source:** https://code.claude.com/docs/en/hooks
- **action:** Alle benutzten Felder unverändert. Neu ab v2.1.295: `"onFailure": "block"` macht einen
  Hook geschlossen versagend. Betrifft eine starre Leitplanke, deshalb nicht nebenbei geändert,
  sondern [[T-0049 Starre Hooks geschlossen versagen lassen]]

## Claude Code — wo die Hooks nicht laufen

- **assumption:** Cloud-Sitzungen laden Hooks und Deny-Regeln aus `.claude/settings.json` nur,
  wenn sie mit genau einem Repo gestartet wurden und keines dazukam. Threads in einem
  claude.ai-Projekt laden sie nie. `CLAUDE.md` und `.claude/rules/` laden trotzdem
- **verified:** 2026-12-27
- **state:** ok
- **source:** https://code.claude.com/docs/en/cloud-environments (Abschnitt "What carries over
  from your setup"), https://code.claude.com/docs/en/claude-projects
- **action:** Als bekannte Umgehung in `.claude/rules/guardrails.md` und
  [[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]] eingetragen. Dort halten nur
  Commit und CI

## Cowork — liest die Repo-Konfiguration nicht

- **assumption:** Cowork-Sessions laden nur die im claude.ai-Konto aktivierten Skills,
  nicht `.claude/skills/` aus einem geklonten Repo. Cloud-Sessions von Claude Code laden
  Projekt-Skills aus dem geklonten Repo sehr wohl.
- **verified:** 2026-12-27
- **state:** ok
- **source:** https://code.claude.com/docs/en/skills (Abschnitt "Skills in Cowork and cloud sessions")
- **action:** Deshalb existiert `cowork/`. Fällt diese Annahme, wird `cowork/` überflüssig.

## Obsidian — Kanban-Dateiformat

- **assumption:** Frontmatter-Schlüssel `kanban-plugin: board`; Lanes als `## Überschrift`;
  Karten als `- [ ] …`; `**Complete**` markiert die Erledigt-Lane; Einstellungsblock
  `%% kanban:settings` am Dateiende
- **verified:** 2026-12-27
- **state:** ok
- **source:** Parser-Quellcode `src/parsers/formats/list.ts` im Repo `community-archive/obsidian-kanban`
- **action:** —

## Obsidian — Kanban-Plugin ohne aktive Wartung

- **assumption:** Kanonisches Repo ist `community-archive/obsidian-kanban`, im Plugin-Verzeichnis
  unter „Obsidian Community Archive" geführt. README sucht weiterhin neue Maintainer. Version
  2.0.51. Stand vom 2026-08-19: letzter Push 2026-03-06, 599 offene Issues
- **verified:** 2026-12-27
- **state:** unknown
- **source:** `community-plugins.json` in `obsidianmd/obsidian-releases`, README und `manifest.json` des
  Repos — abgerufen 2026-12-27
- **action:** Repo, Verzeichniseintrag und Maintainer-Suche bestätigt. Letzter Push und Issue-Zahl
  nicht prüfbar: Die GitHub-API ist aus dieser Sitzung nur für das eigene Repo offen. Risiko
  weiterhin akzeptiert, kein Code hängt am Plugin, das Board bleibt lesbares Markdown.
  Neue Alternative: Obsidian hat laut eigener Hilfe
  (`obsidianmd/obsidian-help`, `en/Bases/Views.md`) ab 1.14 eine eingebaute Kanban-Ansicht in
  Bases. Sie gruppiert nach einem Feld wie `status:`, ein Wechsel wäre ein Umbau von ADR-0003

## GitHub — Schreibzugriff aus Cloud-Sessions

- **assumption:** Cloud-Sessions authentifizieren sich über einen Proxy; das Repo muss der
  Session ausdrücklich zugeordnet sein. Verbindung über die Claude GitHub App oder `/web-setup`.
- **verified:** 2026-12-27
- **state:** ok
- **source:** https://code.claude.com/docs/en/claude-code-on-the-web ,
  https://code.claude.com/docs/en/cloud-environments (Abschnitt "GitHub proxy")
- **action:** siehe [[Git-Proxy verweigert Push - Repo nicht in der Session freigegeben]]

## Aktiver Stack

- **assumption:** Python-Profil (`stacks/python.md`) passt, da alles Code in diesem Repo
  (`.claude/hooks/`, `tools/`) Python ist. Layout und Commands mussten an die Realität
  angepasst werden (kein `src/<package>/`, kein `pyproject.toml`, keine Runtime-Deps).
- **verified:** 2026-12-27
- **state:** changed
- **source:** `stacks/active.md` gegen die installierte Toolchain, PyPI und npm geprüft
- **action:** `stacks/active.md` aktualisiert: Python 3.13.18 lokal, 3.11 in der CI; Tests existieren
  längst; `pytest-cov` und `pip-audit` sind nicht installiert. `mypy` ist sauber. `ruff check .`
  meldet 281 Befunde aus wechselnden Standardregeln, weil kein Regelsatz festgelegt ist:
  [[T-0050 Regelsatz für ruff festschreiben]]. `stacks/typescript.md` nennt jetzt TypeScript 6.0

## Leitplanken — Scharfschaltung

- **assumption:** Jede starre Leitplanke beantwortet ihren Kanarienvogel mit der Ablehnung;
  der pre-commit-Engpass ist installiert und stammt von uns
- **verified:** 2026-12-27
- **state:** ok — `python3 tools/check_armed.py`: acht von acht ARMED
- **source:** tools/check_armed.py (lokal, kein Netzzugriff nötig)
- **action:** Bei FAILED zuerst den Interpreter prüfen (python3 vorhanden?), dann den
  jeweiligen Hook einzeln mit check_armed eingrenzen. Nicht weiterarbeiten, solange eine
  starre Prüfung offen versagt.
