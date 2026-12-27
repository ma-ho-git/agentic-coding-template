---
title: Spec-Driven-Development - was andere Projekte machen
type: knowledge
tags: [topic/requirements, topic/agents]
status: active
created: 2026-08-20
updated: 2026-12-27
review_after: 2027-03-27
related: ["[[ADR-0006 Zwei Klassen von Leitplanken]]", "[[ADR-0010 Eigene Umsetzung statt Fremdbasis]]", "[[Sommerville Software Engineering - was das Template übernimmt]]", "[[00-index]]"]
---

# Spec-Driven-Development - was andere Projekte machen

## Kurz

Marktumschau vor dem Ausbau des Leitplanken-Konzepts. Beantwortet: gibt es das schon, was
können wir übernehmen, und wo ist unser Ansatz tatsächlich stärker.

**Wichtigste Änderung seit August:** Maschinelle Durchsetzung gibt es inzwischen auch bei anderen,
als Erweiterung zu Spec Kit. Siehe Abschnitt „Durchsetzung bei anderen“.

## Kernpunkte — Begriffe

- **Vibe Coding** (Karpathy): prompten, Ergebnis übernehmen, laufen lassen — ohne den Code
  zu lesen.
- **Vibe Engineering** (Simon Willison, Oktober 2025): diszipliniertes Arbeiten mit
  Coding-Agenten. Jeder Diff wird gelesen, alles läuft über Versionskontrolle, Tests sind
  Pflicht, Verantwortung bleibt beim Menschen.
- Willison selbst schreibt im Mai 2026, dass die Grenze in seiner eigenen Arbeit
  verschwimmt. Seit Februar 2026 bevorzugt Willison den Begriff **Agentic Engineering**.
  „Vibe Engineering“ ist also der ältere Name. Beide beschreiben eine Haltung, keine
  erzwungene Praxis. **Genau diese
  Lücke füllt eine Werkzeugkette mit Durchsetzung.**

## Kernpunkte — die Projekte

| Projekt | Stand 2026-12-27 | Kern |
| --- | --- | --- |
| GitHub Spec Kit | 1.5.1 vom 2026-12-15, MIT, ~148k Sterne | Ablauf `constitution → specify → plan → tasks → implement → converge`; `clarify`, `checklist`, `analyze` wahlweise; Workflows mit Freigabeschranken, 219 Erweiterungen im Community-Katalog |
| BMAD-Method | 7.3.0 vom 2026-12-23, MIT, ~55k Sterne | Benannte Agentenrollen, ein koordinierender Hauptagent, kurzer Weg für kleine Änderungen |
| OpenSpec | 2.4.2 vom 2026-12-21, MIT, ~74k Sterne | leichtgewichtig, ein Ordner je Änderung, ausdrücklich ohne starre Schranken |
| AWS Kiro | kommerziell, IDE | Spec-first als IDE; im Dezember nicht erneut geprüft |

> Korrigiert am 2026-12-27: Versionen und Größen vom August ersetzt. OpenSpec galt als „kleiner“ und
> ist inzwischen größer als BMAD

Berichtete Wirkung von SDD laut Anbietern: drei- bis zehnfach höhere Erstlauf-Trefferquote
bei nicht-trivialen Aufgaben. **Anbieterangabe, nicht unabhängig geprüft.**

## Was wir übernehmen sollten

- **`/clarify` als eigener Schritt** vor der Planung: unterspezifizierte Stellen gezielt
  auflösen. Wir erledigen das bisher nebenbei in `/req-elicit`.
- **Generierte Checklisten je Projekt** statt einer festen Prüfliste (Spec Kit
  `/checklist`).
- **Konsistenzprüfung über Artefakte hinweg** (Spec Kit `/analyze`) — bei uns bereits als
  Code vorhanden (`tools/check_traceability.py`), also stärker.

## Wo unser Ansatz stärker ist

Im **Kern** von Spec Kit bleibt die Constitution Prosa, die der Agent lesen und befolgen soll. In den
READMEs von BMAD und OpenSpec steht ebenfalls keine Durchsetzung für Anwenderprojekte. Das ist die
Schwäche, die [[ADR-0002 Prüfbare Vorgaben in Hooks statt in Prosa]] adressiert. Als
Alleinstellungsmerkmal taugt sie nicht mehr, siehe nächster Abschnitt.

## Durchsetzung bei anderen (neu, 2026-12-27)

- **Spec Kit selbst** reicht Agenten-Ereignisse an Erweiterungen weiter (`pre_tool_use`, `stop` …) und
  führt deren Skripte direkt aus. Das ist die Grundlage, noch keine Prüfung
- **`spec-gates`** (MIT, 0.7.1, seit Juli 2026 im Katalog) setzt an denselben drei Stellen an wie wir:
  Agent, Git, CI. Eine Regeldatei, ein Prüfskript für alle drei, 21 Kanarienvögel als Selbsttest.
  Blockiert geschützte Dateien, gefährliche Befehle und das Beenden mit roten Prüfungen. Dazu
  ausführbare Abnahmekriterien je Aufgabe
- **`workflow-gates`** (MIT, 1.2.0, seit Dezember 2026) prüft jeden Zustandswechsel einer Aufgabe im
  Code und bindet Freigaben an einen Hash des Gezeigten. Braucht PowerShell 7.4 und die GitHub-CLI
- Vorbehalte: Beide kommen von kleinen Drittanbietern, der Katalog prüft ihren Code nicht. `spec-gates` nennt
  sich selbst „early and evolving“. Ausprobiert und verglichen:
  [[Spec Kit mit spec-gates im Vergleich]]
- **Folge:** Die Bedingung unter „Revidieren wenn“ in [[ADR-0010 Eigene Umsetzung statt Fremdbasis]] ist
  erfüllt. Entscheidung: [[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]

> Korrigiert am 2026-12-27: Hier stand, Spec Kit und BMAD kennten keine Durchsetzung. Für Spec Kit samt
> Erweiterungen stimmt das nicht, und `spec-gates` ist laut Katalog schon am
> 2026-07-09 angelegt, die Umschau im August hat es übersehen

## Einordnung aus der Leitplanken-Literatur

Die Guardrails-Literatur bestätigt das Modell ausdrücklich in drei Schichten:

1. **Soft Guardrails** — Anweisungen in natürlicher Sprache. Schwächste Schicht, durch
   Umformulierung oder Prompt-Injection umgehbar.
2. **Traffic Screening** — Laufzeitprüfung bewegter Daten. Für Coding-Agenten kaum relevant.
3. **Hard Boundaries** — deterministisch, im Code oder in der Infrastruktur. Vom Modell
   nicht überschreibbar.

Claude-Code-Hooks mit **Exit-Code 2** sind Schicht 3: der Agent kann sie nicht überstimmen.
Empfehlung der Literatur wörtlich sinngemäß: blockieren bei den Grenzen, die nie nachgeben
dürfen — warnen bei den weicheren Konventionen.

## Was uns fehlt (Stand der Umschau)

- Keines der Projekte adressiert **unerfahrene Anwender**. Alle setzen voraus, dass jemand
  eine Anforderung beurteilen kann. Das ist unsere Zielgruppen-Lücke, nicht nur unsere.
  > Nicht verifizierbar am 2026-12-27: In den READMEs steht nichts dazu, das ist aber kein Beleg
- **Proportionalität** haben inzwischen auch andere: BMAD schickt kleine Änderungen direkt an den
  Entwickler-Agenten und staffelt die Planung nach Umfang und Tragweite, Spec Kit trennt kurzen und
  vollen Ablauf
  > Korrigiert am 2026-12-27: Hier stand, keines der Projekte kenne das

## Quellen

Abgerufen 2026-12-27:

- https://github.com/github/spec-kit — README, `docs/extensions/api.md`, `docs/workflows/overview.md`,
  `extensions/catalog.community.json`
- https://github.com/schwichtgit/spec-gates — README
- https://github.com/nkdAgility/spec-kit-definition-of-workflow — README
- https://github.com/bmad-code-org/BMAD-METHOD und https://github.com/Fission-AI/OpenSpec — READMEs;
  Versionen aus der npm-Registry
- https://www.testmuai.com/blog/spec-driven-development-tools/ — Sternzahlen Stand November 2026,
  über die Websuche, aus zweiter Hand
- https://simonwillison.net/2025/Oct/7/vibe-engineering/ — Nachtrag zum Begriff vom Februar 2026, über
  die Websuche, Host gesperrt

Aus der ersten Umschau:

- https://simonwillison.net/2026/May/6/vibe-coding-and-agentic-engineering/ — abgerufen 2026-08-20
- https://www.marktechpost.com/2026/05/08/9-best-ai-tools-for-spec-driven-development-in-2026-kiro-bmad-gsd-and-more-compare/ — abgerufen 2026-08-20
- https://idanhabler.medium.com/building-safer-agents-soft-guardrails-hard-boundaries-and-the-layers-between-14205d709b93 — Drei-Schichten-Modell, abgerufen 2026-08-20
- https://dev.to/aws/ai-agent-guardrails-rules-that-llms-cannot-bypass-596d — Durchsetzung per Hook, abgerufen 2026-08-20
- Sternzahlen stammen aus Übersichtsartikeln, nicht aus der GitHub-API — als Größenordnung zu lesen.
