# agent-tool-usage scratchpad

## 2026-12-29 — daily retrospective finding

- State: day report 12-28 18:00 to 12-29 18:00: all 5 critic sessions had "permission denied" shell calls (15 total). agent-engineer fixed `.opencode/agents/critic.md` (lists allowed commands, widens `git status` to `git status *`; uncommitted, untested live). Retrospective's 12-29 sessions show no denied calls; no memory session ran, so the `memory.md` tweak is unconfirmed.
- Discovered: critic denials came from unallowed parts of compound commands (`echo`, `head`, `pwd`, `ls`, `git branch`, `rev-parse`, `git -C`) and `git status` with arguments. `check_rules.py` reports the `agents-evolve-cleverly…` rule edited in dd332cf without a `rules.md` version entry; unfixed.
- Decided: nothing on the script-takeover candidate, `scripts/session_report.py` printing the denied commands (diagnosis needed a session database lookup): open user decision, since the goal description says the report stays as it is.
- Next: confirm no critic denials and no memory denials in the next reports.

## 2026-12-26 — daily retrospective finding

- State: day report 12-25 18:00 to 12-26 18:00 showed the retrospective (`ses_..._14`) and memory (`ses_d51a3bb9...`) sessions each with "failed: shell 1 (permission denied)"; the 12-26 retrospective also had a denied `git log`. agent-engineer tweaked `.opencode/agents/retrospective.md` and `memory.md` (uncommitted, untested live).
- Discovered: causes were the retrospective calling `git log` and the memory agent calling a chained `ls`/`cat`/`git` command. No failed outcomes.
- Decided: no new scripting candidate.
- Next: confirm neither agent has denied shell calls in the next report.

## 2026-12-25 — daily retrospective finding

- State: in the day report for 12-24 18:00 to 12-25 18:00, the 12-24 daily retrospective (`ses_aut_26aefb999001BtnoMQQx8hnt6V_13`, claude-opus-5) ran 0s with 0 tokens and no tool calls, so no retrospective happened; the report still showed "failed: none". Follow-up session "Daily retro fallback failure" (`ses_d527c0cc0ffekGJzKBWbOTWhRB`) had agent-engineer fix fallbacks and model refs.
- Discovered: a session that never ran is not surfaced as failed. Script-takeover candidate: `scripts/session_report.py` flags sessions with 0 tokens and no tool calls as failed.
- Decided: nothing agreed; the goal description says the report and daily retrospective stay as they are, so the candidate is not in scope.
- Next: open user decision — whether to change the report to flag such sessions as failed.
