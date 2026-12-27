---
description: First run after cloning this template. Verifies that the template's assumptions about Claude Code, Cowork, GitHub and the chosen stack still hold, adapts the repo where they do not, then gives the user a short orientation. Use on the first request in a freshly cloned repository, or when the environment manifest is older than 30 days.
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Write, Edit, Bash
---

# Bootstrap

Run this before any other work in a fresh clone. Do it visibly, not silently.

## Step 1 — Verify the template's assumptions

`knowledge/90-meta/environment-manifest.md` lists every external assumption this template
depends on, with the date it was last verified and the source URL.

**First decide whether there is anything to do.** An entry counts as stale when its
`verified` date is older than 30 days or missing. If **no** entry is stale, this step is
done: fetch nothing, change nothing, and tell the user so — „Die Annahmen wurden zuletzt am
<Datum> geprüft, das ist innerhalb der 30 Tage" — rather than skipping it in silence.

A clone inherits the **template's** verification dates. Cloned today, everything is fresh and
this step is a no-op; cloned in six months, everything is stale and gets checked. That is the
intended behaviour, not an oversight.

For each entry that **is** stale:

1. Fetch the source and compare against the `assumption` text.
2. Mark the entry `ok`, `changed`, or `unknown`, and set `verified` to today.
3. If `changed`: fix the affected file in this repo **now**, and note what you changed
   in the entry's `action` field. If the fix is larger than a few lines, create a task
   instead and put it in the `Ready` lane.

The entries worth the most attention when they are stale — this is *what* to check, not a
list to work through regardless:

- Claude Code configuration surfaces — `CLAUDE.md`, `.claude/rules/`, `.claude/skills/`,
  `.claude/agents/`, hook event names and the settings schema.
- Whether Cowork can now read repository configuration directly. If yes, `cowork/` becomes
  redundant — say so.
- The hook payload fields used in `.claude/hooks/` (`tool_input.file_path`, `tool_input.command`,
  `permissionDecision`, `additionalContext`).
- The obsidian-kanban board file format used by `knowledge/10-pm/board.md`.
- The active stack profile in `stacks/`: current stable versions, test runner, linter,
  and the dominant docstring standard.

Do not rewrite entries you did not verify. An honest `unknown` beats a guessed `ok`.

## Step 2 — Set up the project

1. Ask the user for the project name and one-sentence purpose if `knowledge/00-index.md`
   still contains the placeholder.
2. Ask which stack profile applies. Copy the chosen file from `stacks/` to `stacks/active.md`
   and fill in the concrete commands.
3. Replace the template placeholders in `knowledge/00-index.md` and `README.md`.
4. Delete `examples/` — it demonstrates the workflow and is not part of a real project.
5. **Install the commit choke point:** `python3 tools/install_hooks.py`. From then on
   every commit runs every rule check (`tools/check_all.py --staged`) - including files
   written through Bash or another editor, which the Write|Edit hooks never see. An
   existing pre-commit hook of the user's own is left alone and reported.
   Then **prove the guardrails fire**: `python3 tools/check_armed.py` - every guardrail
   must answer its canary with a refusal (ARMED on every line). Record the result as the
   "Leitplanken - Scharfschaltung" entry in the environment manifest. A FAILED line means
   the rigid layer is silently absent - stop and fix that before anything else.
   Run `claude --version` too: before 2.1.295 a hook that never starts lets the call through
   (`ADR-0015`). Tell the user and recommend an update; it is not a blocker.
6. **Hand the template over** (Step 2a), then determine the **project scope** (Step 2b).

## Step 2a — Hand the template over to this project

**Before Step 3, never after.** Run `python3 tools/handover.py --apply`.

The template's own state travels with every clone. Until this has run, the project carries
`baseline_status` and `scan_status` from the template - its **start gate is open before a
single requirement exists**, and `/req-elicit` reads the same field and goes into stage mode,
skipping framework elicitation entirely. That is why this cannot wait until after Step 3.

What it does: closes both gate markers, empties the board, and **archives** the template's
own requirements, tasks, ADRs, progress log and scenario to `knowledge/90-meta/beispiel/`.
Archived, not deleted - a beginner learns more from a filled-in example than from an empty
form. Say that when you report it, and offer to delete the archive if the user prefers.

The eight framework documents - `baseline.md`, `vision.md`, `stakeholders.md`,
`constraints.md`, `glossary.md`, `risks.md`, `fremdloesungen.md`, `fremdkomponenten.md` -
are **replaced by empty forms** with fill-in prompts. Replaced rather than archived: Obsidian
resolves a wikilink by name, and two files called „Rahmen und Startgate" would make every
link to it ambiguous. Read the prompts before Step 3 - they say what belongs in each
document, and that is what Step 3 is about to elicit. Never append to a form; the whole
point is that it holds this project's answers and nobody else's.

Knowledge notes and troubleshooting entries stay: they describe the tooling this project
keeps using, not what the template once decided.

## Step 2b — Determine the project scope

The scope decides how much gets written down, and nothing else. Ask it here, before
eliciting requirements — it sets how deep Step 3 goes.

Explain before asking, then propose. Do not make the user guess what the words mean:

> Wie groß ist das hier gedacht? Das ändert nur, wie viel dokumentiert wird — geprüft wird
> in allen drei Fällen dasselbe.
>
> - **skript** — einmalige Sache, nur für dich, niemand pflegt das weiter
> - **werkzeug** — du gibst es weiter, aber es bleibt überschaubar
> - **produkt** — wird über längere Zeit gepflegt, mehrere Leute arbeiten daran
>
> Nach dem, was du bisher beschrieben hast, würde ich **werkzeug** nehmen. Passt das?

Then do both of these, in the same step:

1. Write the value into `.claude/hooks/config.json` as `project_scope`
   (`skript` | `werkzeug` | `produkt`). It is what hooks and skills read.
2. Write the **reason** into the Projektzuschnitt section of
   `knowledge/05-requirements/baseline.md`, in the user's own words. A scope without a
   recorded reason is an excuse rather than a decision, and the next agent cannot tell
   which it was.

Unsure, or the user does not care → `produkt`. Falling back costs writing, never safety.

Say plainly what the scope does **not** change: requirements are elicited in every scope,
all six categories are asked in every scope, TDD holds in every scope, and every rigid
guardrail stays armed (`.claude/rules/guardrails.md`). Only documentation duty and the
depth of the answers scale (`.claude/rules/workflow.md`).

## Step 3 — Elicit the framework, before any task

This comes **before** the board, not after. A task without a requirement is work nobody
asked for, and a board seeded ahead of the requirements invites exactly that.

0. **Offer the scenario first** — `/szenario`. Optional, asked once: the user describes the
   project in their own words, and the elicitation derives from that instead of starting
   cold. A beginner can narrate a plan long before they can answer six requirement
   categories. A no is a complete answer; the scenario can be added later.
1. Run `/req-elicit` in framework mode. It clarifies what is being built and walks all six
   categories: functional, technical, organisational, security, legal, quality.
2. Run `/req-validate` and report the findings.
3. Ask the user to set `baseline_status: vereinbart` in
   `knowledge/05-requirements/baseline.md`. **Never set it yourself** — an agent proposes
   the framework, the human agrees it.
4. Only then seed the board with `/task-new`, each task naming the requirement it serves.

If the user wants to postpone this, say plainly what it costs: without an agreed framework
the target artefact stays vague, and architecture-shaping constraints surface after work is
already finished. Then let them decide.

## Step 3a — Check for leftovers

Run `python3 tools/handover.py` (check mode - it changes nothing). It answers two
different questions and prints them apart:

- `PENDING` — still the template's: gate markers, leftover history. Only `--apply` fixes it,
  and none of it may remain.
- `TO FILL` / `to fill` — empty forms waiting for this project's answers. Not a defect; work.
  The four core documents — `README.md`, `knowledge/00-index.md`, `vision.md`, `baseline.md` —
  must be filled before code is written, so they fail the check. The rest is a to-do list:
  `fremdloesungen.md` stays open until `/solution-scan`, and the others may wait as long as
  the user wants them to.

No `PENDING` line and no core document left over: then orient the user. Deliberately **not**
a CI check: in the template repository red is the correct answer, so CI would be red forever.
It belongs here, at the one moment a clone stops being a template.

## Step 4 — Orient the user

Then, and only then, tell the user — **short, three headings, no preamble**:

**Was das Projekt macht** — one or two sentences.

**Erste Schritte** — the three next concrete actions, in order.

**Deine Aufgaben** — what only the human can do. Typically:
- decide scope and priorities, approve the board
- provide credentials and access (never paste secrets into the chat)
- review and merge; the agents do not merge on their own
- answer the questions agents raise instead of letting them guess

Write this part in German. Keep it under 20 lines total.

## Step 5 — Record it

Append a progress entry to `knowledge/10-pm/progress/` naming what you verified,
what changed, and what you set up.
