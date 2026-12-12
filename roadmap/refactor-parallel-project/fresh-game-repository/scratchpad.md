# Scratchpad — fresh-game-repository

## 2026-12-12 — steps 1–5 built: magical-masters bootstrapped

- State: `LucasWillemsens/magical-masters` main = `b5582be` on top of the remote's initial README commit; checkout at `/home/lucas/MMM/magical-masters`. Carried from megans main `e366214` via `git archive`: `mysite/`, `MMM/` (migrations byte-identical), `var/www/static/`, `manage.py`, `.gitignore`, `frontend-tests.txt`, `scripts/production.*`, `scripts/pr_environments.*` + their tests. Added `requirements.txt` and a hand-written README. Step 6 (deployment-source selector) is another agent's.
- Seams: `WORKING_REPO` defaults to `BASE_DIR.parent / authentic-software-engineering-platform`; `production.py` passes an inherited `MMM_WORKING_REPO` through, else that sibling of its own root. Dashboard loads `rules_format.py` / `session_report.py` lazily from the working repo (absent → failure signals empty, rule accept raises a clear ValueError). `STATICFILES_DIRS` skips missing `assets/downloaded/`.
- Tests: the 4 dashboard end-to-end tests copy the tooling from the scaffolding checkout into their scratch repo and skip when it is absent.
- Verified: check + 262 tests pass with and without the scaffolding checkout (4 skipped without); runserver without scaffolding serves `/`, `/MMM/title/`, `/static/band.css` with 200; dashboard renders 200 with no scaffolding; a copy of the production DB plans no migrations.
- Open: dashboard `deploy_production` runs `scripts/production.py` inside the working repo — wrong once the working repo is the scaffolding checkout; settle with step 6. Until agents run in the scaffolding repo, deploying from magical-masters needs `MMM_WORKING_REPO=/home/lucas/MMM/repo` to keep today's dashboard data.
- Next: README generation from the revised roadmap (step 4 later half); feature-parity goal.
