---
title: Wikilink über Zeilenumbruch wird nicht erkannt
type: troubleshooting
tags: [topic/meta, stack/obsidian]
status: active
created: 2026-08-20
updated: 2026-12-26
review_after: 2027-08-20
error_text: ["ERROR *wikilink wrapped across lines"]
related: ["[[Konventionen der Wissensdatenbank]]", "[[00-index]]"]
---

# Wikilink über Zeilenumbruch wird nicht erkannt

## Kurz

`check_vault.py` lehnt einen Wikilink ab, obwohl die Zielnotiz existiert und der Name stimmt.
Ursache ist ein Zeilenumbruch **innerhalb** der Klammern.

## Symptom

```
ERROR 2026-08.md: wikilink wrapped across lines [[REQ-0007 Grenzen für Funktionsgröße und Benennung]]
```

Bis 2026-12-26 stand hier `broken wikilink`, und die Meldung brach mitten im Namen ab. Diese
Meldung bedeutet jetzt nur noch: Die Zielnotiz gibt es nicht.

## Kontext

- Beim Schreiben von Fortschritts- und Aufgabennotizen, wenn eine Zeile die übliche
  Zeilenbreite überschreitet und der Umbruch mitten in den Linktext fällt.
- **Dreimal** aufgetreten am 2026-08-20, in Fortschritts- und Aufgabennotizen. Die dritte
  Fundstelle entstand, nachdem diese Notiz bereits geschrieben war — der Fehler passiert
  beim Formatieren, nicht aus Unkenntnis.

## Ursache

Die Linkerkennung arbeitet zeilenweise. Ein über zwei Zeilen verteilter `[[…]]`-Ausdruck ist
für sie ein geöffneter, nie geschlossener Link — der Rest des Namens steht in der nächsten
Zeile und wird nie gelesen. Obsidian selbst verhält sich genauso.

## Lösung

Den Link geschlossen auf eine Zeile setzen, notfalls den Satz davor umbrechen:

```markdown
… drückt gegen die flexiblen Größengrenzen
  ([[REQ-0007 Grenzen für Funktionsgröße und Benennung]]); und …
```

## Sackgassen

- Nach einem Tippfehler im Dateinamen suchen. Der Name war beide Male korrekt.

## Vorbeugung

- **Wikilinks nie umbrechen.** Lieber eine zu lange Zeile als ein toter Link — oder den
  Umbruch **vor** die öffnende Klammer legen. Praktisch heißt das: einen langen Link am
  Zeilenanfang beginnen, nicht am Zeilenende anhängen.
- `check_vault.py` nach jedem Anhängen an eine Vault-Datei laufen lassen; der Fehler ist
  sofort sichtbar und in einer Zeile behoben.
