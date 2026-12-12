# Scratchpad — hosted-production-environment

## 2026-12-12 — steps 1–7 built and rehearsed; cutover pending

- State: VPS (srv2267939, Ubuntu 26.04, 1 CPU / 3.8 GB) serves production + one rehearsed PR env through its own Caddy and a registered tunnel. (Superseded by the cutover section below.)
- Access (local `~/.ssh/config`): `mmm-vps` = `lucas@179.67.206.13` (runs managers, owns checkout), `mmm-vps-root` = root (systemd, apt). Key-based, `~/.ssh/id_ed25519`. Not yet recorded in `scripts/production.md` (step 13 docs).
- Layout mirrors WSL: user `lucas` (linger on, in `systemd-journal`), working checkout `/home/lucas/MMM/repo` (origin `https://github.com/LucasWillemsens/Megans-Magische-Meesters.git` — https, not ssh, pushing via `gh auth setup-git`), venv `/home/lucas/MMM/venv` (Django 5.2.19, allauth[socialaccount] 65.19.7, gunicorn, jinja2) first on PATH via top of `~/.bashrc`, so `python3 scripts/...` matches the docs. Siblings `magical-masters`, `authentic-software-engineering-platform` go beside `repo/` later.
- git identity on VPS = local (`AuthenticXP` / geobawz@gmail.com), `pull.rebase true`; gh 2.46 logged in as AuthenticXP, token in `~/.config/gh/hosts.yml`. Push dry-run OK. Open question for step 10: hosted-dashboard commits authored as the agent identity are indistinguishable from agent commits under the "user-authored commit" rule.
- Packages: Caddy 2.11.9 from the official cloudsmith apt repo (Ubuntu's 2.6.2 rejects an empty imported `routes.caddy`); packaged `caddy.service` disabled. cloudflared 2026.12.0 .deb. ufw on, only OpenSSH allowed (8000/8080/81xx bind 0.0.0.0 and must not be public).
- Configs: `/home/lucas/.config/caddy/Caddyfile` (identical shape to WSL), `/home/lucas/.cloudflared/config.yml` + credentials JSON. cert.pem stays local only.
- Tunnel: `mmm-vps`, ID `4813d047-1a26-4b07-a6e1-a5ba11b719f0` (WSL keeps `22f2fa20-…`). No `route dns` run. Tunnel log: `journalctl -u mmm-tunnel` (not a tunnel.log file).
- systemd (system units, `User=lucas`): `mmm-caddy.service` (`caddy run --watch`), `mmm-tunnel.service` — both enabled, survived a reboot test (4 registered connections). `mmm-pr-sync.service` + `mmm-pr-sync.timer` (OnBootSec 2min, every 5min) installed but DISABLED until cutover: `systemctl enable --now mmm-pr-sync.timer`.
- Data: `assets/downloaded/` copied (empty on WSL too), `production/env.json` copied, db = sqlite-backup-API snapshot of WSL `production/db.sqlite3` taken 2026-12-12 ~14:14 UTC (integrity ok). Rehearsal snapshot — replace at cutover step 8b.
- Rehearsal (Host header → 127.0.0.1:8080 on VPS), all 200: `www` `/`, `/MMM/title/`, `/static/account.css`, `/static/MMM/profile.jpg`, `/MMM/player/1/` (shows Lucas), `/MMM/game/25/`; `/MMM/dashboard/` 302 (login required, expected). PR env via `pr_environments.py rebuild 40` (merged PR; no open PRs exist) → `pr-40` `/MMM/title/` and `/static/cards.css` 200; it posted a ready comment on PR 40. After the reboot test production was redeployed (ready, e366214) and pr-40 stopped (retained).
- Discovered: WSL Caddy and cloudflared were already down before this session (tunnel.log last entry 2026-12-09) — public www returns Cloudflare 530. Not touched per instructions.

## 2026-12-12 — step 8 cutover done (still serving megans-magische-meesters main e366214)

- WSL: `production.py stop` run (stopped at 8e88355); no WSL PR-sync loop or runserver was running; WSL Caddy/cloudflared were already down and left down. WSL checkout, db, and `~/.cloudflared/22f2fa20-….json` kept as rollback.
- DB: fresh sqlite-backup-API copy of WSL `production/db.sqlite3` (integrity ok, 7 players, max game id 25) replaced the rehearsal snapshot; VPS `deploy --force` → ready e366214.
- DNS: `www`, apex, `*` CNAMEs now → `4813d047-1a26-4b07-a6e1-a5ba11b719f0.cfargotunnel.com` (proxied, so `dig` shows Cloudflare IPs only). `tunnel info` shows a connector only on the VPS tunnel; the WSL tunnel has none.
- Gotcha: `cloudflared tunnel route dns <name> <host>` used the tunnel in local `~/.cloudflared/config.yml` (WSL 22f2fa20) instead of the named tunnel — the first attempt re-pointed `www` to WSL. Fix: run with `--config <temp yml naming the target tunnel>` and pass the tunnel ID.
- `mmm-pr-sync.timer` enabled + one sync run (no open PRs; pr-40 stays stopped).
- Public cache-busted checks, all 200 (cf-cache DYNAMIC): `www` `/`, `/MMM/title/`, `/static/account.css`, `/static/MMM/profile.jpg`, `/MMM/player/1/` (shows Lucas).
- Apex `https://paintedpillars.com/` → 404 from the tunnel: ingress only matches `*.paintedpillars.com` (same config as WSL, so already the case before). Fixing it needs an apex ingress rule + a Caddy apex→www redirect.
- Not yet verified: Google sign-in → `/MMM/admin/` (needs the user in a browser).
- Rollback, in order:
  1. Locally: `printf 'tunnel: 22f2fa20-d8ee-4b09-952f-10b422e5491b\ncredentials-file: /home/lucas/.cloudflared/22f2fa20-d8ee-4b09-952f-10b422e5491b.json\n' > /tmp/opencode/wsl-route.yml`, then for each of `www.paintedpillars.com`, `paintedpillars.com`, `*.paintedpillars.com`: `cloudflared --config /tmp/opencode/wsl-route.yml tunnel route dns --overwrite-dns 22f2fa20-d8ee-4b09-952f-10b422e5491b <host>`.
  2. `ssh mmm-vps-root 'systemctl disable --now mmm-pr-sync.timer'`; `ssh mmm-vps 'cd ~/MMM/repo && python3 scripts/production.py stop'`.
  3. Copy the VPS db back with the backup API (`ssh mmm-vps "python3 -c \"import sqlite3;s=sqlite3.connect('MMM/repo/var/deployments/production/db.sqlite3');d=sqlite3.connect('/tmp/db.bak');s.backup(d)\""`, then `scp mmm-vps:/tmp/db.bak var/deployments/production/db.sqlite3` locally and delete `/tmp/db.bak` on the VPS).
  4. On WSL: boot Caddy and cloudflared per the server-boot skill, then `python3 scripts/production.py deploy --force`.
- Next: steps 9–11 code; step 13 docs; apex 404 fix if wanted.

## 2026-12-12 — fix: timer sync killed its PR servers

- Bug: `mmm-pr-sync.service` (oneshot) left PR #41 `ready` on 8101 with nothing listening → public 502. Cause: default `KillMode=control-group` kills the runserver children when the oneshot deactivates.
- Fix: drop-in `/etc/systemd/system/mmm-pr-sync.service.d/keep-servers.conf` with `KillMode=process`. A unit-started sync rebuilt pr-41 (the dead server triggers a rebuild). The runserver (pid 7642) survived that run and the next timer run (14:36:40). Public `https://pr-41.paintedpillars.com/MMM/title/?cb=…` → `<title>Magical Masters`. The journal's "Unit process … remains running after unit stopped" line is expected.
- Production is not exposed: no unit starts `production.py`; it runs from an SSH session (lucas has linger on). Any future unit that runs `production.py deploy` needs the same `KillMode=process` (or a long-running service type).

## 2026-12-12 — steps 10–11 built in magical-masters (main 8938723)

- State: `MMM/dashboard_data.commit_dashboard_edit` runs after every save except steering: it commits the saved paths that git does not ignore with `git commit -- <paths>`, so other staged work stays out. It then runs `pull --rebase --autostash` and `push`. A failure, including a rebase conflict (which is aborted), is written to `.git/mmm-dashboard-push-failure`, the commit stays local, a red note at the top of the dashboard shows it, and the next successful save clears it. Saves in the game (user reports/ideas plus snapshots) go through the same path.
- Gate: `DASHBOARD_GIT_COMMITS` is on only when the `MMM_WORKING_REPO` env var is set (production manager). Author = `MMM_DASHBOARD_GIT_AUTHOR`; production.py passes `dashboard_git_author` from `production/env.json`. When `MMM_WORKING_REPO` is set but the author is missing, the file is written without a commit and the dashboard shows "Commit author not configured". There is no fallback.
- Convention: author `Lucas <l.j.willemsens@umail.leidenuniv.nl>` + committer `AuthenticXP` = the user's own edit made through the dashboard (user direction, same as a manual commit).
- Gotcha: the production `manage.py test` gate inherits `MMM_WORKING_REPO`, so dashboard test classes that save into non-git scratch dirs now carry `@override_settings(DASHBOARD_GIT_COMMITS=False)`.
- Step 11: no code change was needed. The new e2e test points HOME at an empty dir: the page renders 200 and send-prompt shows "unreachable".
- Next (orchestrator): port the production.py diff (dict renamed to `STORED_SETTING_ENV_NAMES` + the `dashboard_git_author` entry) to megans PR #41. Add `"dashboard_git_author": "Lucas <l.j.willemsens@umail.leidenuniv.nl>"` to VPS `production/env.json`, deploy, then check the acceptance criteria live.

## 2026-12-12 — steps 9–12: VPS production switched to magical-masters

- Canonical scratchpad now lives in the scaffolding repo (`authentic-software-engineering-platform`); this file was saved there through the hosted dashboard. The megans copy is stale from here on.
- VPS checkouts (https + gh, AuthenticXP, on main): `/home/lucas/MMM/magical-masters`, `/home/lucas/MMM/authentic-software-engineering-platform`; `/home/lucas/MMM/repo` stays on megans main (runs the PR-sync timer, holds `var/deployments/`).
- Rehearsal (separate deployments dir, sqlite-backup snapshot + env.json copy, port 8300, magical-masters 09d6fc7): `migrate --plan` = no operations; all gates passed. All returned 200 through a temporary Caddy: `/`, `/music/`, `/MMM/title/`, `/static/account.css`, `/static/band.css`, `/static/MMM/profile.jpg`, `/MMM/player/1/` (Lucas), `/MMM/game/25/`, and its result page. Existing games 23–25 are finished, so their `/board/` URLs 302 to the result page, the same as on megans. A real-HTTP bot game (POST `/MMM/play/`, board actions) reached `/MMM/game/26/result/2/` with a 200. Rehearsal slot torn down afterwards.
- Switch: `production/db.before-switch.sqlite3` (`.backup`, integrity ok) and `dashboard_git_author` added to `env.json`. Deploy command, run on the VPS:
  `cd ~/MMM/magical-masters && MMM_PRODUCTION_DEPLOYMENTS_DIR=/home/lucas/MMM/repo/var/deployments MMM_PRODUCTION_EXTRA_STATIC=/home/lucas/MMM/repo/assets/downloaded MMM_WORKING_REPO=/home/lucas/MMM/authentic-software-engineering-platform python3 scripts/production.py deploy --source magical-masters`
  → ready, source magical-masters, 0175083 (main moved past the rehearsed 09d6fc7 by the dashboard message fix; the gates re-ran green). `status` needs the same `MMM_PRODUCTION_DEPLOYMENTS_DIR`.
- Public (cache-busted) 200: `/`, `/music/`, `/MMM/title/` (`<title>Magical Masters`), `/static/account.css`, `/static/MMM/profile.jpg`, `/MMM/player/1/` (Lucas).
- Rollback to megans (from `~/MMM/magical-masters`, with the env vars above): `python3 scripts/production.py stop`; `sqlite3 /home/lucas/MMM/repo/var/deployments/production/db.sqlite3 ".restore /home/lucas/MMM/repo/var/deployments/production/db.before-switch.sqlite3"` (optional; it discards game state written since); then `python3 scripts/production.py deploy --source megans --force`.
- Caveats: after a VPS reboot, restart production with the magical-masters command above, not megans' `scripts/production.py` (megans main has no selector and would rebuild megans). PR-sync timer still runs megans' `pr_environments.py`.

## 2026-12-12 — magical-masters PR environments, reboot-safe production, step 13 docs

- **mm PR environments.** magical-masters `838f140` adds `MMM_PR_HOST_PREFIX` (default `pr`) and defaults the canonical repo to magical-masters. On the VPS, mm PRs are served at **`mm-pr-<n>.paintedpillars.com`**, because the two repos number PRs independently and `pr-<n>` would collide. They use ports 8500+ and their own state and routes in `~/MMM/magical-masters/var/deployments/`, imported by the main Caddyfile beside megans' routes. They run through `~/MMM/bin/pr-environments-mm` with `~/MMM/pr-environments-mm.env`, from the `mmm-pr-sync-mm.service` and `.timer` units (`KillMode=process` in the unit).
- **E2E check.** Throwaway mm PR #1 (docs only): the sync built it, `https://mm-pr-1.paintedpillars.com/MMM/title/` served `<title>Magical Masters`, the static file returned 200, and the PR got a ready comment. After closing the PR, the env stays ready by design (closed PRs keep serving). `stop 1` emptied the routes file and the host now returns Caddy's empty 200. With an empty routes file, Caddy logs an "Import file is empty" warning every few seconds (harmless).
- **Production on the VPS** runs only through `~/MMM/bin/production <cmd>`, which loads `~/MMM/production.env` (DEPLOYMENTS_DIR, EXTRA_STATIC, WORKING_REPO). `production.py` now passes `MMM_PRODUCTION_EXTRA_STATIC` to gunicorn as well (checked in its /proc environ), so the dashboard redeploy repeats the manual deploy. `mmm-production.service` (oneshot, `KillMode=process`, enabled) runs `bin/production deploy` on boot. A reboot test passed: all units came up and production served 838f140 again.
- **Megans PR #41 merged at 15:05**, before my docs commit `72466dc` landed on its branch, so that commit is open as megans **PR #43**. After the reboot, pr-41's env was correctly marked stopped (the PR is closed).
- **Docs.** magical-masters `b85614a` (production.md Host section, pr_environments.md Host setup); megans PR #43 `72466dc` (same docs plus skills); scaffolding `8e9827c` (deployment and server-boot skills). WSL appears only as the rollback path.
- **Left for agent-engineer.** `.opencode/agents/deployment.md` and `devops.md` still mention WSL, and the deployment agent's permissions need the `ssh mmm-vps …` / `ssh mmm-vps-root 'systemctl …'` commands.
