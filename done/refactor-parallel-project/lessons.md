# Lessons — refactor-parallel-project

## 2026-12-12 — Two-repo seams and the hosted environment plan

- One env-var setting per repository role keeps the split tractable: `MMM_SCAFFOLDING_REPO` (roadmap/, done/, ci_fixes/ inputs) and `MMM_WORKING_REPO` (dashboard reads/saves) both default to the script's own repo root, so unset behavior stays byte-identical and the move is a configuration change rather than a rewrite. The README stays a game-repo artefact: only its roadmap inputs follow the setting.
- `scripts/ci.py --dry-run` still runs the test suite and the README refresh; only git operations and `done/` writes are gated — previewing on a dirty tree has real effects.
- The band site is not a separate deployment: `mysite/urls.py` serves `MMM/band_views.py` at the root of the same Django project, so "deploy the band site" means running `scripts/production.py` — and the deployment-source selector must carry the band site with `magical masters`.
- The dashboard follows its host by co-location, not by remote reads: `scripts/production.py` sets `MMM_WORKING_REPO` to its own repo root, and `MMM/dashboard_data.py` plus `MMM/opencode_server.py` read host-local files, `git`, `gh`, `~/.local/share/opencode/opencode.db`, and `~/.local/state/opencode/service.json`. Running the deploy from a checkout on another host moves every dashboard read and action there with ~no code change; an SSH-backed layer would wrap nearly every function and be discarded once agents run on that host.
- Those reads already degrade safely: `_session_db` returns None when the DB is missing and `server_report`/the send-prompt view catch `OSError`, so a host without OpenCode shows empty meters instead of a 500.
- `STEERING.md` is live-only and machine-local by design (gitignored): it steers the agents running on that machine, so steering saves never commit, push, or sync between hosts.
- A cloudflared tunnel ID must never be reused on a second host — Cloudflare would load-balance live traffic across both. A host migration needs its own tunnel credentials and a DNS repoint as the cutover switch.

## 2026-12-12 — Split repositories built, refactored, and served from the VPS

- Bootstrapping a repo from `git archive` of a known commit onto fresh history keeps migrations byte-identical; `migrate --plan` against a copy of the production DB (no operations) is the switch-safety check.
- Game-side code that needs scaffolding tooling (`rules_format.py`, `session_report.py`) loads it lazily from the working repo and degrades when absent; degraded output must say "unavailable", not "none" — the first version claimed there were no failure signals.
- Splitting views around shared seams (`battle_rules.run_enemy_phase`, `take_board_action`) puts the HTML board and the API on one code path, so their behavior converges.
- A behavior-preserving refactor is proven by diffing, not by new tests: before/after HTML snapshots of every page (whitespace, attribute and class order normalized) plus a differential run of both apps on a production-DB copy with `random.seed(n)` before every request; every remaining diff is listed and justified.
- A deterministic game walk needs no shuffle control: single-card-type decks (Resolve-only challenger, Visciousness-only bot) fix the specials' outcomes whatever the order.
- Playwright + Django gotchas: `DJANGO_ALLOW_ASYNC_UNSAFE` for browser and ORM in one thread; face-down cards carry only `<input name="card_id">`; click-to-flip leaves a `.ghost` copy in `.cardRow`; the test client keeps expired play cookies — drop them as a browser does; the dashboard is 404 in debug test runs unless `DASHBOARD_ENABLED=True`.
- Switching the production source rebuilds `production/repo/` in place (`remote set-url` + reset + `clean -fdx`); an rmtree orphans the running gunicorn's cwd check and leaves the port bound. Every manager command needs the same `MMM_PRODUCTION_DEPLOYMENTS_DIR` — the VPS wraps them in `~/MMM/bin/production`, which loads `~/MMM/production.env`.
- Take a sqlite backup-API snapshot before each production switch; it is the rollback (`production/db.before-switch.sqlite3`).
- systemd oneshot units that start servers (`mmm-pr-sync`, `mmm-production`) need `KillMode=process`: the default `control-group` kills the spawned servers when the oneshot deactivates (state `ready`, nothing listening → 502).
- `cloudflared tunnel route dns <name> <host>` routes to the tunnel in `~/.cloudflared/config.yml`, not the named one — pass `--config` with a temp yml naming the target tunnel ID.
- Ubuntu's packaged Caddy 2.6.2 rejects an empty imported routes file; the official Caddy apt repo (2.11+) only warns. The managers bind 0.0.0.0, so ufw allows only OpenSSH.
- The tunnel ingress matches only `*.paintedpillars.com`; the apex returns 404 until an apex ingress rule plus a Caddy apex→www redirect exist.
- Two repos number PRs independently, so their PR environments need separate host prefixes (`MMM_PR_HOST_PREFIX`; magical-masters serves `mm-pr-<n>`), port ranges, and state dirs.
- Hosted dashboard saves commit only the saved, non-ignored paths, then `pull --rebase` and push; a failure keeps the commit local and shows a persistent note. Author = the user, committer = the agent identity, so a dashboard edit counts as user direction; with no author configured nothing is committed. The production test gate inherits `MMM_WORKING_REPO`, so tests saving into non-git dirs disable `DASHBOARD_GIT_COMMITS`.

## 2026-12-12 — OpenCode and the host services run on the VPS itself

- The host needs no fixed user or path: the wrappers in magical-masters `deploy/vps/bin` resolve the MMM root as the parent of their own checkout, and `deploy/vps/install.sh` renders `systemd --user` unit, Caddyfile, and cloudflared templates with that root and `$HOME`. Root is a one-time step (packages, `loginctl enable-linger`, Playwright OS deps).
- OpenCode v2.5.1 keeps provider credentials in `opencode.db` (`credential` table), not in a file: move them with `opencode auth export | ssh host 'opencode auth import'`, never copying the session DB. `opencode serve --service` writes `~/.local/state/opencode/service.json`, which the co-located dashboard reads.
- Every unit whose processes start servers needs `KillMode=process` — including `mmm-opencode`, because agents run the managers from its shells.
- A subagent cannot create a subagent-prompting automation; a headless top-level `opencode run --auto` on the target host can. Pause the old host's copy so the retrospective runs once a day.
