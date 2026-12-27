---
title: Fremdlösungen
aliases: ["Fremdlösungen"]
type: knowledge
tags: [topic/requirements, topic/meta]
status: active
scan_status: gesucht
created: 2026-08-20
updated: 2026-12-27
review_after: 2027-02-20
related: ["[[Rahmen und Startgate]]", "[[Spec-Driven-Development - was andere Projekte machen]]", "[[ADR-0010 Eigene Umsetzung statt Fremdbasis]]", "[[ADR-0011 Das Startgate hat zwei Bedingungen]]", "[[00-index]]"]
---

# Fremdlösungen

> **Diese Datei hält fest, ob vor dem Codieren nach einer bestehenden Lösung gesucht wurde.**
> Gesucht **oder** bewusst übersprungen sind beide gültige Antworten — nicht beantwortet ist
> keine. `check_gate.py` liest `scan_status` und verweigert Produktivcode, solange `offen`
> steht oder die Datei fehlt ([[ADR-0011 Das Startgate hat zwei Bedingungen]]).
>
<!-- template-placeholder -->
> **Für ein eigenes Projekt:** Inhalt ersetzen, `scan_status` auf `offen` zurücksetzen.

## Kurz

Die billigste Zeile Code ist die, die jemand anderes schon geschrieben und gewartet hat.
Deshalb wird nach der Erhebung und **vor** der ersten Codeaufgabe einmal geschaut, ob es das
Gesuchte schon gibt — gemessen an den vereinbarten Anforderungen, nicht am Bauchgefühl.

Ablauf: `/solution-scan`. Regeln: `.claude/rules/workflow.md`.

## Status

| Feld | Wert |
| --- | --- |
| `scan_status` | `gesucht` |
| Durchgeführt am | 2026-08-20 (Marktumschau bereits am 2026-08-20 im Rahmen von T-0019) |
| Befunde | [[Spec-Driven-Development - was andere Projekte machen]] |
| Entscheidung | [[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]], ersetzt [[ADR-0010 Eigene Umsetzung statt Fremdbasis]] |

## Geprüfte Kandidaten

| Kandidat | Lizenz | Wartung | Anforderungsabgleich |
| --- | --- | --- | --- |
| GitHub Spec Kit | MIT | aktiv | erfüllt Ablaufsteuerung; **nicht** [[REQ-0011 Prüfbare Vorgaben werden durchgesetzt, nicht empfohlen]] — die „Constitution" ist reine Prosa |
| BMAD-Method | quelloffen | aktiv | Rollenmodell nützlich; Durchsetzung ebenfalls nur Prosa |
| AWS Kiro | kommerziell, IDE | aktiv | scheidet aus: kein klonbares Repository-Template, Bindung an eine IDE |
| OpenSpec | quelloffen | kleiner | leichtgewichtig, deckt weniger ab als Spec Kit |

Stand vom August, die Entscheidungsgrundlage von ADR-0010.

### Neuer Abgleich vom 2026-12-27

| Kandidat | Lizenz | Wartung | Anforderungsabgleich |
| --- | --- | --- | --- |
| Spec Kit mit `spec-gates` | MIT | aktiv, die Erweiterung hängt an einer Person | 4 erfüllt, 11 teilweise, 14 nicht; es fehlen u. a. [[REQ-0008 Contract-Kommentar macht den Wirkungsradius lesbar]] und die Wissensdatenbank |
| Spec Kit mit `workflow-gates` | MIT | aktiv, eine Person, wenige Wochen alt | scheidet aus: PowerShell und Board als GitHub-Issues, gegen [[Randbedingungen]] |

Je Anforderung und mit Messwerten: [[Spec Kit mit spec-gates im Vergleich]]. Entschieden am
2026-12-27: [[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]].

**Sonderfall dieses Repositories:** Die Umschau entstand vor diesem Verfahren und trägt
deshalb nicht das vollständige Kandidatenraster aus `/solution-scan` — Abrufdaten und
Wartungsstände stehen in der verlinkten Notiz, nicht hier. Für ein neu geklontes Projekt
gilt der normale Weg.

## Übernommene Fremdkomponenten

Keine. Es wurde keine Fremdbasis übernommen — siehe
[[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]. Wird später eine übernommen, kommt sie in
das Register der Fremdkomponenten samt ihrer Lizenzpflichten (T-0029).
