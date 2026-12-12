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
