---
title: Spec Kit mit spec-gates im Vergleich
type: knowledge
tags: [topic/requirements, topic/guardrails, stack/claude-code]
status: active
created: 2026-12-27
updated: 2026-12-27
review_after: 2027-03-27
related: ["[[ADR-0016 Eigenbau behalten und Ideen aus spec-gates übernehmen]]", "[[Spec-Driven-Development - was andere Projekte machen]]", "[[Durchsetzungsschicht - Ankerpunkte und bekannte Umgehungen]]"]
---

# Spec Kit mit spec-gates im Vergleich

## Kurz

Praktischer Vergleich für [[T-0052 Eigenbau gegen Spec Kit mit Erweiterungen neu abwägen]]: Was leisten Spec Kit und
seine zwei Erweiterungen mit Durchsetzung, gemessen an unseren Anforderungen? Nachschlagen, bevor jemand
„gibt es das nicht schon fertig?“ neu untersucht.

## Kernpunkte

- `spec-gates` setzt an denselben drei Stellen durch wie wir und ist beim Schutz vor gefährlichen Befehlen
  gründlicher
- Unseren Kern hat es **nicht**: Startgate, Contract-Kommentar und Aufgabe-zu-Anforderung sind dort nicht
  vorhanden. „Kein Code vor abgestimmter Spezifikation“ steht als Grundsatz mit `surface: prose` drin,
  wird also ausdrücklich nicht geprüft
- Beides läuft nebeneinander: In einem Klon unserer Vorlage installiert, blieben alle acht Leitplanken scharf
  und unser pre-commit unangetastet
- Eigene Regeln lassen sich einhängen (`hooks.local.d`). Unser Startgate lief dort im Versuch mit vier Zeilen
- `workflow-gates` scheidet aus: braucht PowerShell 7.4, führt das Board als GitHub-Issues

## Die Kandidaten

| | Spec Kit | `spec-gates` | `workflow-gates` |
| --- | --- | --- | --- |
| Geprüfter Stand | 1.5.2.dev0, `571736d` | 0.7.0, `17405d8` | `481f653` |
| Lizenz (Datei gelesen) | MIT | MIT | MIT |
| Wartung | sehr aktiv, etwa wöchentliche Ausgaben, viele Beteiligte | aktiv, 180 Commits von **einer** Person seit Juli 2026, im August und September fast Pause | sehr aktiv, **eine** Person, wenige Wochen alt |
| Braucht | Python 3.11 | Bash, `jq`, Python 3; für die Standardregeln Node, prettier, markdownlint, shellcheck | PowerShell 7.4, angemeldete GitHub-CLI |
| Umfang | — | rund 18 600 Zeilen Shell im Projekt | rund 4 300 Zeilen PowerShell |
| Ausprobiert | ja | ja | nein, nur gelesen: Es hätte echte GitHub-Issues angelegt |

Zum Vergleich: Unsere Hooks und Werkzeuge haben rund 3 000 Zeilen Python und laufen ab 3.9 ohne Zusätze.

## Abgleich mit unseren Anforderungen

Spalte: Spec Kit **zusammen mit** `spec-gates`.

| Anforderung | Erfüllt | Warum |
| --- | --- | --- |
| REQ-0001 Gerüst | teilweise | Ablauf und Prüfungen ja, kein Vault, kein Stack-Profil |
| REQ-0002 Projektmanagement im Vault | nein | Aufgabenliste je Funktion, kein Board |
| REQ-0003, 0004, 0005 Wissensdatenbank | nein | nicht vorgesehen |
| REQ-0006 Testgetrieben | teilweise | „Tests are OPTIONAL“, nur auf Wunsch |
| REQ-0007 Grenzen für Größe und Namen | nein | eigene Prüfungen einhängbar, keine dabei |
| REQ-0008 Contract-Kommentar | nein | nicht vorgesehen |
| REQ-0009 Keine bekannten Lücken | teilweise | Geheimnisse bei Commit und CI, **nicht** beim Schreiben; dafür sind Dateien wie `.env` gesperrt |
| REQ-0010 Projekt nicht gefährden | teilweise | mehr Schreibweisen erkannt als bei uns, aber Push auf `main` und `filter-branch` gehen beim Aufruf durch (Commits auf `main` lehnt es ab) |
| REQ-0011 Durchsetzen statt empfehlen | ja | drei Ankerpunkte, 21 Kanarienvögel |
| REQ-0012 Zuordnung der Agenten | nein | nicht vorgesehen |
| REQ-0013 Erstlauf prüft Annahmen | teilweise | `doctor` prüft die Installation, nicht die Annahmen |
| REQ-0014 Subagenten abwägen | nein | nicht vorgesehen |
| REQ-0015 Nutzungsrechte | ja | MIT |
| REQ-0016 Doku-Schema je Sprache | nein | nicht vorgesehen |
| REQ-0017 Anforderungen vor Entwicklung | teilweise | Reihenfolge und Rückfragen ja, keine Sperre, keine Quelle je Anforderung |
| REQ-0018 Hält eigene Vorgaben ein | ja | nutzt sich selbst |
| REQ-0019 Zwei Klassen | teilweise | Schweregrade je Prüfung, dazu „fragt nach“ als dritte Antwort |
| REQ-0020 Unerfahrene Anwender | nein | keine Hilfe zum Verfahren gefunden |
| REQ-0021, 0022 Szenario trägt | teilweise | freie Beschreibung als Einstieg, aber kein Zitat und keine Rückverfolgung |
| REQ-0023 Ausfallverhalten entscheiden | teilweise | `clarify` fragt danach, geprüft wird es nicht |
| REQ-0024 Vorhandene Lösungen prüfen | teilweise | Zusatz `assess` sucht nach Vorläufern, ohne Abgleich je Anforderung |
| REQ-0025 Fremdlizenzen | nein | nicht vorgesehen |
| REQ-0026 Anpassbar | ja | Regeldatei, Vorlagen, eigene Regeln |
| REQ-0027, 0028 Wissen zur rechten Zeit | nein | nicht vorgesehen |
| REQ-0029 Eingebaute Prüfungen | nein | nicht vorgesehen |

Summe über 29 Anforderungen: 4 erfüllt, 11 teilweise, 14 nicht.

## Gemessen: dieselben Aufrufe an beide Regelsätze

„Nein“ = abgelehnt, „fragt“ = Rückfrage an den Menschen, „durch“ = keine Reaktion beim Aufruf.

| Aufruf | wir | `spec-gates` |
| --- | --- | --- |
| erzwungener Push, ausgeschrieben | Nein | Nein |
| erzwungener Push, Kurzschalter zusammengezogen oder `+zweig` | **durch** | Nein |
| Push auf `main` | Nein | durch |
| Push auf `main` als `HEAD:refs/heads/main` oder `zweig:main` | **durch** | durch |
| entfernten Zweig löschen | **durch** | fragt |
| Commit-Prüfung überspringen, ausgeschrieben | Nein | fragt |
| dasselbe zusammengezogen (`-nm`) | **durch** | fragt |
| harter Reset mit `-C .` davor oder Schalter am Ende | **durch** | durch |
| `checkout .`, `checkout -f`, `stash clear` | **durch** | Nein |
| lokalen Zweig hart löschen, `filter-branch` | Nein | durch |
| Download direkt in eine Shell, `chmod 777` | durch | Nein |
| `rm -r -f /etc` | **durch** | Nein |
| Schlüssel in Code oder Markdown schreiben | Nein | durch (erst beim Commit) |
| `.env`, Zertifikat oder Lockfile schreiben | durch | Nein |

- Fett = Lücke in unserem Schutz gegen zerstörerische Befehle. Stand vor
  [[T-0053 git_guard erkennt weitere Schreibweisen]], seitdem lehnt `git_guard` alle fett markierten Fälle ab
- Nachgewiesen am echten Commit: Eine Datei ohne Contract-Block wird normal abgelehnt, mit dem
  zusammengezogenen Schalter geht sie durch. Die CI fängt sie erst beim Push
- Löschbefehle im Projekt nicht verglichen: `spec-gates` nimmt temporäre Verzeichnisse aus, der Versuch lief dort
- Zeit je Shell-Aufruf: wir 0,03 s, `spec-gates` 0,35 bis 0,45 s bei erlaubten Befehlen

## Reibung beim Zusammenbau

- `commit-msg` lehnt unsere Commits ab: Die Zusatzzeile mit dem Mitautor Claude ist verboten, abschaltbar in der
  Regeldatei
- Die Standardregeln verlangen prettier, markdownlint und shellcheck. Unser Repo fällt ohne sie durch
- Die Hooks setzen kein `onFailure`. Fehlt Bash oder dauert es zu lange, läuft der Aufruf weiter

## Was sich zu übernehmen lohnt

- **Geschützte Dateinamen:** `.env`, Schlüssel und Zertifikate schon beim Schreiben ablehnen. Bei uns steht das
  nur als Text in `.claude/rules/security.md`
- **Prüfung beim Beenden:** Der Agent darf nicht aufhören, solange die Prüfungen rot sind. Lässt beim zweiten
  Versuch los, sperrt also niemanden aus
- **„Fragen“ als dritte Antwort** zwischen Verbieten und Durchlassen, für unklare Fälle
- **Ausführbare Abnahmekriterien:** Ein Shell-Schnipsel je Aufgabe, der beim Abschluss laufen muss

## Quellen

Alle abgerufen 2026-12-27 als Klon:

- https://github.com/github/spec-kit
- https://github.com/schwichtgit/spec-gates — README, `docs/how-it-works.md`, Quelltext der Hooks
- https://github.com/nkdAgility/spec-kit-definition-of-workflow — README, `guard.ps1`, `workflow.default.json`
