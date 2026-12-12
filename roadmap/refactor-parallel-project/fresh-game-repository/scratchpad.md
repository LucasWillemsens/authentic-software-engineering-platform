# Scratchpad — fresh-game-repository

## 2026-12-12 — steps 1–5 built: magical-masters bootstrapped

- State: `LucasWillemsens/magical-masters` main = `b5582be` on top of the remote's initial README commit; checkout at `/home/lucas/MMM/magical-masters`. Carried from megans main `e366214` via `git archive`: `mysite/`, `MMM/` (migrations byte-identical), `var/www/static/`, `manage.py`, `.gitignore`, `frontend-tests.txt`, `scripts/production.*`, `scripts/pr_environments.*` + their tests. Added `requirements.txt` and a hand-written README. Step 6 (deployment-source selector) is another agent's.
- Seams: `WORKING_REPO` defaults to `BASE_DIR.parent / authentic-software-engineering-platform`; `production.py` passes an inherited `MMM_WORKING_REPO` through, else that sibling of its own root. Dashboard loads `rules_format.py` / `session_report.py` lazily from the working repo (absent → failure signals empty, rule accept raises a clear ValueError). `STATICFILES_DIRS` skips missing `assets/downloaded/`.
- Tests: the 4 dashboard end-to-end tests copy the tooling from the scaffolding checkout into their scratch repo and skip when it is absent.
- Verified: check + 262 tests pass with and without the scaffolding checkout (4 skipped without); runserver without scaffolding serves `/`, `/MMM/title/`, `/static/band.css` with 200; dashboard renders 200 with no scaffolding; a copy of the production DB plans no migrations.
- Open: dashboard `deploy_production` runs `scripts/production.py` inside the working repo — wrong once the working repo is the scaffolding checkout; settle with step 6. Until agents run in the scaffolding repo, deploying from magical-masters needs `MMM_WORKING_REPO=/home/lucas/MMM/repo` to keep today's dashboard data.
- Next: README generation from the revised roadmap (step 4 later half); feature-parity goal.

## 2026-12-12 — step 6 built: production source selector

- State: `production.py deploy --source megans|magical-masters` (byte-identical in both repos); megans branch `deploy-source-selector` (no PR yet), magical-masters main, scaffolding main carry the agent/skill docs. Not deployed; real production untouched.
- Decisions: clone URL = manager checkout's `origin` with the repo name swapped (keeps ssh on WSL, https on VPS); switch rebuilds `production/repo/` in place via `remote set-url` + reset + `clean -fdx` — an rmtree would orphan the running gunicorn's `/proc/<pid>/cwd` check and leave the port bound. `source` persists in the deployment entry; production state stays in the manager checkout's `var/deployments/` whichever source serves. `deploy` refuses when `MMM_WORKING_REPO` exists and is not on `main`. Working-repo default: inherited, else own checkout when it has `roadmap/`, else the scaffolding sibling.
- Dashboard (magical-masters): redeploy runs `MMM_PRODUCTION_MANAGER` (exported by the manager) from its own checkout and logs to `MMM_PRODUCTION_DEPLOYMENTS_DIR/production/deploy.log`; fallback without them is `BASE_DIR/scripts/production.py` logging under the working repo (kept so the existing dashboard test passes untouched).
- Verified: test_production 44 OK both repos; mm 262 OK; dry exercise on port 8210 with bare mirrors: megans → magical-masters (db row kept, art injected, served 200, bare deploy skipped) → stop → `--source megans --force` back; off-main working repo refused.
- Next: orchestrator opens the megans PR; the cutover agent backs up the VPS db before any first switch.
