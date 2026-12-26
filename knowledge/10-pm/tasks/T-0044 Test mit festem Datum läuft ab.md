---
id: T-0044
title: Test mit festem Datum läuft ab
type: task
implements: ["[[REQ-0018 Das Template hält seine eigenen Vorgaben ein]]"]
status: done
priority: hoch
agent: claude-code
owner: claude-code
created: 2026-12-26
started: 2026-12-26
finished: 2026-12-26
tags: [topic/testing, stack/python]
related: ["[[T-0007 Selbstverifikation des Templates]]"]
---

# T-0044 Test mit festem Datum läuft ab

## Anforderung

[[REQ-0018 Das Template hält seine eigenen Vorgaben ein]] — die Suite muss grün sein.

## Ziel

`test_fresh_manifest_has_no_bootstrap_flag` prüfte ein „frisches" Manifest mit dem festen
Datum 2026-08-19. Nach 30 Tagen gilt es als veraltet: Seit dem 2026-09-19 ist der Test rot,
ohne dass jemand etwas geändert hat. Die CI führt ihn auch in jedem aus der Vorlage erzeugten
Projekt aus, dort war sie seitdem ab dem ersten Push rot.

## Akzeptanzkriterien

- [x] Das „frische" Datum wird aus dem heutigen Tag gebildet
- [x] Die Suite ist grün, kein Test übersprungen

## Kontext

- Der Hook selbst war richtig, nur der Test falsch.

## Agent

`claude-code`

## Abhängigkeiten

- keine
