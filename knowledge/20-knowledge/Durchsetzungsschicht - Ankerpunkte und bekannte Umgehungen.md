---
title: Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen
type: knowledge
tags: [topic/agents, stack/claude-code]
status: active
created: 2026-08-20
updated: 2026-12-27
review_after: 2027-03-27
related: ["[[ADR-0012 Durchsetzung an drei Ankerpunkten]]", "[[ADR-0006 Zwei Klassen von Leitplanken]]", "[[00-index]]"]
---

# Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen

## Kurz

Warum die Hook-Schicht allein nicht trägt, wie die drei Ankerpunkte zusammenwirken, und
welche Umgehungen bekannt und akzeptiert sind. Nachschlagen, bevor jemand die
Durchsetzung „vereinfacht".

## Kernpunkte

- **Hook-Matcher decken nur das jeweilige Tool.** `Write|Edit`-Hooks sehen keinen einzigen
  über Bash geschriebenen Byte. In der Cloud-Umgebung ist Bash der Normalweg — die Lücke war
  hier also der Regelfall, bewiesen an der eigenen Sitzung vom 2026-08-20.
- **Der Commit ist der einzige Engpass, den jeder Schreibweg passiert.** Deshalb läuft dort
  `check_all --staged`; CI wiederholt dasselbe je Push als Rückhalt, dem niemand einen
  Überspring-Schalter mitgeben kann.
- **Die dokumentierte Standard-Umgehung ist der Überspring-Schalter beim Commit** (lang und
  kurz). git_guard verweigert beide für den Agenten, ebenso das Umbiegen des Hook-Pfads.
- **`git_guard` liest den Befehl, nicht seine Wirkung.** Seit
  [[ADR-0017 Befehle zerlegen und Muster als zweites Netz behalten]] erkennt er die üblichen
  Schreibweisen. Unerkannt bleibt, was erst beim Ausführen entsteht: Variablen, `{a,b}`,
  Skriptdateien, git-Aufrufe als Liste in Python, Treffer von `find` über eine Pipe an `rm`. Ebenso `git push` ohne Ziel, während `main`
  ausgecheckt ist. Dagegen hilft der Branch-Schutz auf GitHub
- **Deny-Regeln schützen die Hook-Dateien selbst nicht zuverlässig.** Laut Doku gelten sie für die
  Dateiwerkzeuge und für erkannte Shell-Befehle (`sed`, `tee`, Umleitungen), nicht aber für ein
  Python- oder Node-Skript, das die Datei selbst öffnet. Dagegen hilft nur die Sandbox.
  Konsequenz hier: nicht verhindern, sondern laut machen — CI warnt je geänderter
  Enforcement-Datei.
- **Vor dem Aufruf versagen die Hooks geschlossen, danach offen** (seit 2026-12-27,
  [[ADR-0015 Starre Hooks versagen geschlossen]]). `git_guard` und Startgate lehnen ab, wenn sie
  abstürzen, fehlen oder zu lange brauchen. Die Prüfungen nach dem Schreiben versagen weiter
  offen, dort fangen Commit und CI den Rest. Claude Code vor v2.1.295 kennt `onFailure` nicht:
  Dort bleiben fehlender Interpreter und Zeitüberschreitung offen
  > Korrigiert am 2026-12-27: Als Grund stand hier nur Issue #11226 (Deny-Regeln greifen bei
  > Edit/Write nicht). Die Doku beschreibt die Lücke heute enger, die Folgerung bleibt gleich
- **Der Nachweis bleibt nötig:** `check_armed.py` feuert jede Leitplanke mit einem
  Kanarienvogel und erwartet ARMED — `/bootstrap` protokolliert das im Manifest.
- **Manche Cloud-Sitzungen laden gar keine Hooks** (Stand 2026-12-27): solche mit mehreren
  Repos, solche, denen ein Repo hinzugefügt wurde, und alle Threads eines claude.ai-Projekts.
  Die Regeln laden trotzdem, es sieht also normal aus. Erkennbar daran, dass der Projektstand
  zum Sitzungsbeginn fehlt. Dort halten nur Commit und CI. Quelle: [[Umgebungs-Manifest]]
- **Kanarienvogel-Falle:** AWSs dokumentierter Beispielschlüssel enthält „EXAMPLE" und fällt
  damit absichtlich unter die Platzhalter-Ausnahme der Geheimnisprüfung. Ein Kanarienvogel
  muss wie ein echtes Geheimnis aussehen, sonst prüft er die Ausnahme statt der Regel —
  gefunden beim allerersten Lauf des Selbsttests.

- **Git-Hooks werden nicht mitgeklont.** `.git/hooks/` gehört nicht zum Repository-Inhalt.
  **Jeder frische Klon startet also ohne den Commit-Anker** — am 2026-08-20 an einem echten
  Klon nachgemessen: `check_armed.py` meldete sechs von sieben ARMED, allein der
  pre-commit-Engpass fehlte. Deshalb installiert `/bootstrap` ihn, und deshalb läuft der
  Scharfschaltungs-Nachweis **danach**.
- **Der Zustand der Vorlage reist mit.** `baseline_status` und `scan_status` sind
  maschinenlesbare Gate-Bedingungen und liegen in versionierten Dateien. Ohne
  `tools/handover.py --apply` startet ein Klon mit den Antworten der Vorlage — und
  `/req-elicit` liest dasselbe Feld und überspränge die Rahmenerhebung.

## Details — die Abdeckung

| Anker | Sieht | Sieht nicht |
| --- | --- | --- |
| Tool-Aufruf (Hooks) | Write/Edit des Agenten | Bash-Schreibvorgänge, fremde Editoren, Sitzungen ohne Hooks |
| Commit (pre-commit) | jede gestagte Änderung, egal woher | nie Committetes; entfernten Hook |
| CI (jeder Push) | alles, was die Maschine verlässt; zusätzlich `ruff` | was nie gepusht wird |

Garantie der drei zusammen: Ein Verstoß kommt nicht leise weit. Nicht mehr — und das steht
so auch in `.claude/rules/guardrails.md`.

## Quellen

Recherche vom 2026-08-20; Suchzusammenfassungen, Seitenabrufe vom Egress-Proxy blockiert:

- Hooks-Referenz (Matcher je Tool) — https://code.claude.com/docs/en/hooks-guide
- Reichweite der Deny-Regeln — https://code.claude.com/docs/en/permissions, abgerufen 2026-12-27
- Ursprünglicher Bericht — https://github.com/anthropics/claude-code/issues/11226 (geschlossen;
  am 2026-12-27 nur über die Websuche einsehbar)
- Agenten und der Überspring-Schalter, Schichtenmodell mit CI-Rückhalt —
  https://pydevtools.com/handbook/how-to/how-to-stop-ai-agents-from-bypassing-pre-commit-hooks/
- Pre-commit vs. CI, was wohin gehört — https://tildalice.io/pre-commit-hooks-vs-ci-when-to-skip-local-checks/
- Git-Hooks-Grundlagen — https://git-scm.com/book/en/v2/Customizing-Git-Git-Hooks
