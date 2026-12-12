# authentic-software-engineering-platform
Scaffolding for other projects using an orchestration dashboard for opencode agents that work with directory file-based planning of goals and rules.

## Layout

Check this repository out beside the project it orchestrates, in one parent folder — locally and on a server alike:

```
<parent folder>/                               any path, any user
├── authentic-software-engineering-platform/   roadmap/, done/, rules/, rules.md, AGENTS.md, .opencode/, opencode.json, ci_fixes/, scripts/
└── magical-masters/                           the project; owns the generated README.md
```

This checkout holds the canonical, editable scaffolding: goals (`roadmap/`, `done/`, with their `scratchpad.md`, `lessons.md`, `candidates.md` memory files), `rules/` with the `rules.md` version log, agents and skills in `.opencode/`, and the workflow scripts. `STEERING.md` is machine-local and gitignored.

## Settings

| Variable | Default | Used for |
|---|---|---|
| `MMM_SCAFFOLDING_REPO` | this checkout | `roadmap/`, `done/`, `ci_fixes/` read and written by `scripts/ci.py` and `scripts/update_roadmap.py` |
| `MMM_GAME_REPO` | sibling `../magical-masters` | project checkout: CI git operations, tests (`manage.py test`, skipped when absent), and the generated `README.md` |
| `MMM_WORKING_REPO` | this checkout | OpenCode session directory and PR/git signals in `scripts/session_report.py`; the dashboard's browse/save location |

A second project points `MMM_GAME_REPO` at its own checkout; no game application files are needed.

## Commands

- `python3 scripts/update_roadmap.py` — regenerate the `## Roadmap` section of the project's `README.md` (appended when missing).
- `python3 scripts/ci.py [--dry-run]` — match changes to roadmap goals, update `done/`, run the project's tests, refresh the README; scaffolding changes commit straight to this repository's `main`, project changes go to a PR. `--dry-run` still runs the tests and the README refresh.
- `python3 scripts/session_report.py [--date YYYY-MM-DD]` — day report of OpenCode sessions, read in place from the local database `~/.local/share/opencode/opencode.db`; the database is never copied into or committed to this repository.
