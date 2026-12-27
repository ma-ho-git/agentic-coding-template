---
title: ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen
type: decision
tags: [topic/requirements, topic/guardrails]
status: active
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-06-27
related: ["[[ADR-0010 Eigene Umsetzung statt Fremdbasis]]", "[[Spec Kit mit spec-gates im Vergleich]]", "[[T-0052 Eigenbau gegen Spec Kit mit Erweiterungen neu abwägen]]"]
---

# ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen

## Status

angenommen — entschieden von Marcus (Auftraggeber) am 2026-12-27. Ersetzt
[[ADR-0010 Eigene Umsetzung statt Fremdbasis]].

## Kontext

- ADR-0010 begründet den Eigenbau damit, dass andere Projekte nicht maschinell durchsetzen. Das stimmt nicht
  mehr: `spec-gates` für Spec Kit setzt an Agent, Commit und CI durch
- Beides wurde ausprobiert und je Anforderung verglichen: [[Spec Kit mit spec-gates im Vergleich]]
- Vorgabe des Auftraggebers: Die bisherige Basis bleibt erhalten, Neues kommt hinzu

## Optionen

| Option | Vorteil | Nachteil |
| --- | --- | --- |
| Eigenbau unverändert | kein Aufwand | bekannte Lücken im Befehlsschutz bleiben |
| **Eigenbau behalten, Ideen übernehmen** | schließt die Lücken, bleibt klein und ohne Zusatzprogramme, kein Fremdcode | wir pflegen die Regeln weiter selbst |
| `spec-gates` zusätzlich einbauen | stärkerer Befehlsschutz sofort; lief im Versuch neben unseren Hooks | rund 18 600 Zeilen Shell von einer Person, `jq` und Node nötig, jeder Shell-Aufruf rund 0,4 s langsamer, zwei Regelwerke |
| Auf Spec Kit mit `spec-gates` umziehen | große Gemeinschaft, Ablauf wird anderswo gepflegt | 14 von 29 Anforderungen fehlen ganz, darunter Contract und Wissensdatenbank; braucht Python 3.11; widerspricht der Vorgabe, die Basis zu erhalten |

## Entscheidung

Eigenbau behalten, gezielt Ideen übernehmen. **Code** wird nicht übernommen.

Der Grund ist ein anderer als in ADR-0010. Durchsetzung an sich haben andere jetzt auch. Was fehlt, ist **was**
wir durchsetzen: Anforderung vor Code, Aufgabe mit Anforderung, Contract am Code, dazu die
Wissensdatenbank und die Führung für unerfahrene Anwender.

## Konsequenzen

- [[ADR-0010 Eigene Umsetzung statt Fremdbasis]] ist durch diesen ADR ersetzt
- Die Lücken im eigenen Befehlsschutz werden unabhängig von dieser Entscheidung geschlossen: [[T-0053 git_guard erkennt weitere Schreibweisen]]
- Zwei Ideen werden einzeln als Anforderung vorgelegt, gebaut wird erst nach Zustimmung:
  [[REQ-0030 Geheimnisdateien werden abgelehnt]] und
  [[REQ-0031 Rote Prüfungen gehen vor dem Ende zurück an den Agenten]]
- Später zu prüfen: ausführbare Abnahmekriterien
- Wir tragen die Pflege weiter allein, während Spec Kit schnell wächst. Der Abstand kann kleiner werden

## Revidieren wenn

- Spec Kit oder eine gepflegte Erweiterung sperrt Code vor vereinbarten Anforderungen und verknüpft Aufgaben mit
  Anforderungen
- `spec-gates` bekommt mehrere Betreuer und eine Fassung ohne Zusatzprogramme. Dann den Befehlsschutz dorthin
  abgeben
- Die Pflege unserer Hooks kostet mehr Zeit als die Arbeit an den Anforderungen
