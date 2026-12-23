# Two-Tier Memory for Personal AI Agents

A practical memory system for long-running personal agents: keep the memory
loaded every turn small, and move detail to searchable secondary memory from
the start.

## The problem

Agent memory tends to grow in the wrong place. Every conversation adds facts,
history, comparisons, and caveats to the main memory file. That file is then
re-read constantly, so its cost is paid again on every tool call and every
turn. Eventually the agent is spending most of its context budget remembering
details it rarely needs.

## The model

### Tier 1: main memory

Loaded routinely. It contains only the operational core:

- conclusions
- deadlines
- next actions
- durable preferences
- pointers to detail

Each item should fit in one or two lines.

### Tier 2: secondary memory

Not loaded routinely. It contains:

- history and rationale
- detailed comparisons
- amounts and conditions
- old candidates
- long operational notes
- topic files

Secondary memory is searched when needed, not carried everywhere.

## Write-time routing

Do not write everything into main memory and clean it later. Route at write
time:

| Information | Destination |
|---|---|
| Conclusion, deadline, next action | Main memory |
| History, rationale, detailed comparison | Secondary memory |
| Topic-specific long notes | Topic file |
| Temporary progress or diagnostics | Working file, not memory |
| Secrets and credentials | Secure vault, never memory |

Main memory should reference the detail instead of copying it.

### Pointer format

A bare link is not enough. Each pointer should say when to load the detail:

```markdown
- **Project A**: current conclusion in one line.
  - `LOAD IF`: schedule, preparation, or prior decisions are discussed.
  - `REF`: `memory/secondary/project_a.md#schedule-and-prep`
```

Before answering, scan main memory for matching `LOAD IF` conditions. If one
matches, read the referenced section instead of guessing. Keep file paths
ASCII, include a section anchor or unique search tag, and limit each main-memory
item to three lines: conclusion, `LOAD IF`, and `REF`.

### Abstention

Do not search secondary memory by default. If no `LOAD IF` condition matches,
answer from main memory and the current conversation. Unrelated history
pollutes context and costs tokens. Exception: immediately before creating a
new proposal, check the relevant topic including archived rejection history.

### Epistemic state

Tag durable claims by reliability: `hypothesis`, `unverified`, `verified`, or
`refuted`. Usefulness is not evidence. Later reasoning must not silently depend
on an `unverified` claim.

### Dead ends stay visible

Do not bury failed approaches entirely in secondary memory. Keep a one-line
dead-end list in main memory, with a pointer to the full failure log:

```markdown
## Dead Ends
- Approach X: failed because condition Y could not be closed.
  - `LOAD IF`: a similar approach is proposed again.
  - `REF`: `memory/secondary/project_a.md#dead-ends`
```

The headline prevents the next session from proudly retrying the same broken
idea; the detail stays in secondary memory.

## Maintenance cadence

- **Wednesday:** move detail that leaked into main memory to secondary memory.
- **Sunday:** full review. Remove duplicates, completed items, stale facts,
  and provenance notes that no longer affect decisions.
- **Threshold trigger:** if main memory exceeds 25 KB, run the review
  immediately instead of waiting for the weekly cadence.
- **Backup:** after the weekly review, copy memory files to versioned backup
  storage and retain a small number of generations.

The exact days are less important than having both a light routing pass and a
full review.

## Mechanical checks

Before semantic review, run deterministic checks:

- main-memory size against the threshold, plus an estimated token count for
  visibility
- main-memory items longer than three lines
- exact duplicate lines across main and secondary memory
- secret-like patterns, reporting file names only and never values
- past dates in main memory for human or agent judgment

See [`scripts/check_memory.py`](scripts/check_memory.py).

## What not to store

- passwords, API keys, tokens, or recovery codes
- routine tool-call logs
- temporary progress that will not matter later
- provenance notes on every item when they do not affect decisions
- the same fact in several places

## Failure modes

See [`docs/failure-modes.md`](docs/failure-modes.md).

## Templates

- [`templates/main-memory.md`](templates/main-memory.md)
- [`templates/secondary-memory.md`](templates/secondary-memory.md)
- [`templates/weekly-review.md`](templates/weekly-review.md)

## Status

This is an unofficial field guide, not a product or API. It is designed for
agents whose memory is stored in editable files.

Licensed under the MIT License. See [`LICENSE`](LICENSE).
