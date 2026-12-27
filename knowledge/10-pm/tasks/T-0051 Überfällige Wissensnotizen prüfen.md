---
id: T-0051
title: Überfällige Wissensnotizen prüfen
type: task
implements: ["[[REQ-0005 Veraltetes Wissen wird gekennzeichnet statt gelöscht]]"]
infrastruktur:
status: done
priority: mittel
agent: claude-code
owner: claude-code
created: 2026-12-27
started: 2026-12-27
finished: 2026-12-27
tags: [topic/meta]
related: ["[[Umgebungs-Manifest]]", "[[Spec-Driven-Development - was andere Projekte machen]]"]
---

# T-0051 Überfällige Wissensnotizen prüfen

## Anforderung

REQ-0005: Die Wissensdatenbank wird aktuell gehalten, Überholtes gekennzeichnet statt gelöscht. Hier
der erste volle Durchgang von `/kb-review`, vom Auftraggeber beauftragt.

## Ziel

Keine Notiz ist über ihr `review_after` hinaus, jede geprüfte Aussage stimmt oder trägt einen Vermerk.

## Akzeptanzkriterien

- [x] Alle 13 überfälligen Notizen gegen Code, aktuelle Doku oder Originalquelle geprüft
- [x] Falsches korrigiert und mit `> Korrigiert am …` vermerkt, nichts gelöscht
- [x] Nicht Prüfbares als solches gekennzeichnet
- [x] `check_vault.py` und `check_traceability.py` melden 0 Fehler
- [x] Der Sitzungsstart meldet keine überfälligen Notizen mehr

## Kontext

- Verfahren: `/kb-review`
- Folgeaufgabe: [[T-0052 Eigenbau gegen Spec Kit mit Erweiterungen neu abwägen]]

## Agent

`claude-code` — Prüfung gegen Code und Hooks dieses Repos

## Abhängigkeiten

- keine

## Prüfung

Entfällt: nur Dokumentation geändert, kein Quellcode.

## Notizen

| Notiz | Ergebnis |
| --- | --- |
| [[Rahmen und Startgate]] | korrigiert: Nachweis zu REQ-0026 galt als offen, zwei Listeneinträge verrutscht |
| [[Randbedingungen]] | korrigiert: Mindestfassung Python 3.9 fehlte |
| [[Risiken]] | ergänzt: zwei neue Risiken |
| [[ADR-0004 Cowork über ein leichtes Paket anbinden]] | bestätigt |
| [[Cowork liest die Repo-Konfiguration nicht]] | korrigiert: Projekte, Konto-Skills, Hooks in der Cloud |
| [[Dokumentationsstandards je Sprache]] | korrigiert: `pydocstyle` ist eingestellt |
| [[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]] | korrigiert: Reichweite der Deny-Regeln |
| [[Konfigurationsebenen von Claude Code]] | korrigiert: Skills ohne Neustart, neue Felder für Hooks |
| [[Obsidian-Kanban Dateiformat]] | ergänzt: eingebaute Ansicht; Wartungszahlen nicht prüfbar |
| [[Spec-Driven-Development - was andere Projekte machen]] | korrigiert: andere setzen inzwischen auch maschinell durch |
| [[Git-Proxy verweigert Push - Repo nicht in der Session freigegeben]] | korrigiert: API und Archive brauchen immer eine Freigabe |
| [[SessionStart meldet BOOTSTRAP REQUIRED trotz aktuellem Manifest]] | bestätigt am Code |
| [[matches_any() exemption trifft falsche Pfade]] | bestätigt, Beispiele nachgestellt |

- Gesperrte Hosts: simonwillison.net, tsdoc.org, typedoc.org. Nur über die Websuche bestätigt
- Der Bereich mit der größten Drift ist die Marktumschau: vier Monate alt, die Kernaussage war überholt
