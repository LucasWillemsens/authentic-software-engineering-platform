---
name: Server Boot
description: Bring the paintedpillars.com host infrastructure back up for Megans Magische Meesters — diagnose and restart the VPS's systemd --user services (mmm-caddy proxy on port 8080, mmm-tunnel cloudflared tunnel, the PR-sync timers, mmm-production, mmm-opencode) locally on the VPS, separating Cloudflare 530 (tunnel/proxy down) from 502 (backend Django down), with the verification checklist; backend rebuilds stay with the deployment managers. Use when public PR/production URLs return Cloudflare 530 or 502, when the VPS was rebooted, or when the tunnel or origin proxy is unreachable.
---

# Server Boot

Every paintedpillars.com URL is served by the VPS this agent runs on. Its
services are `systemd --user` units of the serving user, with linger on, so
they start on boot without a login and a reboot normally needs nothing.
Check or restart them only when the user asks to bring the site back up, or
while handling their report that it is down. Never do it as a side effect of
other work. Commands run locally from the scaffolding checkout.

## The services

| Unit | What it runs |
| --- | --- |
| `mmm-caddy.service` | Caddy on port **8080** (never 80), `--watch`, config `~/.config/caddy/Caddyfile` |
| `mmm-tunnel.service` | cloudflared tunnel `mmm-vps` (`4813d047-1a26-4b07-a6e1-a5ba11b719f0`), config `~/.cloudflared/config.yml` |
| `mmm-production.service` | oneshot `bin/production deploy` on boot (production backend, port 8000) |
| `mmm-pr-sync.timer` / `mmm-pr-sync-mm.timer` | 5-minute PR syncs for megans (`pr-<n>`) and magical-masters (`mm-pr-<n>`) |
| `mmm-opencode.service` | the OpenCode server this agent runs in — never restart it from a session |

The templates, `install.sh`, and the `KillMode=process` requirement of the
units that start servers are documented in
`../magical-masters/deploy/vps/README.md`; the Caddyfile shape and tunnel
in `../magical-masters/scripts/pr_environments.md` (Host setup).

## Diagnose what is down

```
systemctl --user is-active mmm-caddy mmm-tunnel mmm-production mmm-pr-sync.timer mmm-pr-sync-mm.timer
```

Read the public symptom together with that list:

- **Cloudflare 530**: the tunnel/proxy layer is down. Usually
  `mmm-tunnel` is inactive, or the tunnel ID in DNS is not the VPS tunnel.
  Restart what is inactive.
- **502**: Caddy is up, but the backend behind it is not running. Re-run
  the backend's manager (see the boundary below); never restart the proxy
  for a 502.
- A unit that will not stay up: read its log with
  `journalctl --user -u <unit> -n 50 --no-pager`.

## Restart

```
systemctl --user restart mmm-caddy
systemctl --user restart mmm-tunnel
```

Restart only what the diagnosis showed as down.

## Verify before reporting success

1. **Units.** The `systemctl --user is-active` line above shows every unit `active`.
2. **Through the proxy.**
   `curl -s -o /dev/null -w "%{http_code}" -H "Host: www.paintedpillars.com" http://127.0.0.1:8080/MMM/title/`
   returns 200; substitute a live PR host from the managers' `status`.
   `journalctl --user -u mmm-tunnel --no-pager -g "Registered tunnel connection"`
   shows a line since the last start.
3. **Public, cache-busted.** Cloudflare caches 530 responses, so a plain
   hit can show a stale outage:
   `curl -s -o /dev/null -w "%{http_code}" "https://<env-host>/MMM/title/?cb=$(date +%s)"`
   returns 200.

## Boundary: backends are the managers' to restart

Only the managers start the Django servers behind the proxy, under the
`deployment` skill's authorization rules and commands:

- **Production** (gunicorn, port 8000): `mmm-production.service` redeploys
  it on boot. Otherwise run `../magical-masters/deploy/vps/bin/production deploy`.
- **Per-PR environments** (runserver, ports 8100+ and 8500+): the next
  timer run rebuilds each open PR's dead server, or run that repository's
  `sync` / `rebuild <pr>`, or `systemctl --user start mmm-pr-sync.service`
  / `mmm-pr-sync-mm.service`.

## Rollback host: WSL (needs the user's PC)

The previous host, a WSL workspace on the user's PC, is kept only as the
rollback path described in `../magical-masters/scripts/production.md`
(Rollback to WSL); it cannot be reached or booted from the VPS. It has no
systemd units. After DNS points back at its tunnel
(`22f2fa20-d8ee-4b09-952f-10b422e5491b`), the user boots it on the PC from
its home directory there:

```
nohup caddy run --config ~/.config/caddy/Caddyfile --watch > ~/.config/caddy/caddy.log 2>&1 &
nohup cloudflared --config ~/.cloudflared/config.yml tunnel run > ~/.cloudflared/tunnel.log 2>&1 &
```

`--config` must come before `tunnel run`. Never run one tunnel ID on both
hosts: Cloudflare would split live traffic between them.
