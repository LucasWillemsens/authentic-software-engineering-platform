# Scratchpad — scaffolding-repository

## 2026-12-12 — bootstrap of authentic-software-engineering-platform

- State: steps 1–3, 5 (tooling side), 6, 7 done in `/home/lucas/MMM/authentic-software-engineering-platform`, pushed to its `main` at `e7835b9` (fresh history on the initial README commit). Content imported via `git archive` of this repo's `main` at `e366214`; this repo is untouched (removal of the copies is a later PR).
- Tooling defaults: `MMM_SCAFFOLDING_REPO` = own checkout, `MMM_GAME_REPO` = sibling `../magical-masters`, `MMM_WORKING_REPO` (session_report) = own checkout. `ci.py` skips Django tests when the project has no `manage.py` and exits clearly when the game checkout is missing; `update_roadmap.py` appends a `## Roadmap` section when the README has none, and creates the README when absent.
- Decision: removed `SECTION_ORDER`/`SECTION_TITLES` from `update_roadmap.py` — the user's own `##REMOVE` marker (commit f989d2d); sections now render alphabetically with kebab-case titles.
- Decision: commits in the new repo use the agent identity (AuthenticXP) via local git config; the clone's global identity is LucasWillemsens.
- Verified: dry-run against a game-less git repo (tests skipped, README written) and against a temp copy of magical-masters (262 tests OK, README section appended); scaffolding tool tests 40 passed; session_report with default and with `MMM_WORKING_REPO=/home/lucas/MMM/repo` (16 sessions).
- Open / next: the game repo's dashboard still loads `scripts/session_report.py` and `rules_format.py` from its own tree and `production.py` sets `MMM_WORKING_REPO` to its own root — both must point at the scaffolding checkout (fresh-game-repository / hosted-production-environment). Deployment agent + deployment/server-boot skills were copied with `.opencode/` although they drive the game's managers; decide their home. Then delete the copies here (acceptance 1).
