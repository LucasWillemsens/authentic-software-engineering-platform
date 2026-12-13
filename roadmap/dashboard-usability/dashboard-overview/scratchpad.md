# dashboard-overview scratchpad

## 2026-12-13 — planning (dashboard-usability root)

State:
- Steps 1–2 already render in the sibling project checkout `magical-masters/` (this repo holds only the roadmap): `#overview` section in `MMM/jinja2/MMM/dashboard.jinja2` with three `.dashboardModeSummary` cards (`data-section` mindmap/sessions/memory), fed by `MMM/dashboard_views.py` (`wipGoals`, `overviewSessions = sessions[:4]`, `steeringPreview`, `overviewCandidates`, `recentMemoryEntries`) and `MMM/dashboard_data.py` (`wip_goals()` caps subgoals at `OVERVIEW_SUBGOALS=10`; `recent_memory_entries()` newest section per scratchpad/lessons, cap 6, 200-char excerpts). Clicking a summary opens its mode (`var/www/static/dashboard.js` lines 36–38); goal rows inside open the mindmap detail with `stopPropagation` (lines 26–34).
- Remaining work is user-authored steps 3–4 (commit `d8e3927`, LucasWillemsens): mobile horizontal swipe + equal-height cutoff. Current CSS (`var/www/static/dashboard.css` lines 68–75) is a wrapping grid `repeat(auto-fit, minmax(19rem, 1fr))`, `align-items: stretch`, container `min-height: calc(100vh - 11rem)` — equal heights only within a row (a 2+1 wrap breaks it), no cutoff, and narrow screens stack vertically (no swipe). No other `@media` width rule touches the overview.

Decisions / open questions (for orchestrator — do not build past these silently):
- Step 4's literal text contradicts itself when the shortest summary is shorter than the viewport ("cut off at the shortest" vs "entire viewport at minimum"). Planned reading: common height = max(viewport-available height, shortest summary's natural height), overflow cut off at that common height inside the card. Simpler fallback: common height = exactly the viewport-available height (CSS-only, no measuring). Needs orchestrator/user confirmation before building; the acceptance criteria are written to hold under either reading except the exact height when all summaries are taller than the viewport.
- Step 1 wording vs rendered content: "current priorities" — planning summary shows priority-ordered/colored WIP goals, not the marked `planningPriorities` (Top priorities section); "rules/candidates status" — improving summary shows open candidates only, no rules status; operational "as much as fit" is a hard cap of 4 sessions. Existing journey assertions in `MMM/tests.py` (~19095–19804, `_DashboardOverviewModes` walker) assert exactly this content, including "no counts". Recommendation: treat the rendered summaries as satisfying step 1 and build only steps 3–4; adding priorities/rules-status blocks is scope the user did not separately ask for. Confirm upward, not in code.

Risks / patterns to reuse:
- Keep the markup hooks the walkers and JS read: `.dashboardModeSummary[data-section]`, `.dashboardModeTitle`, `.dashboardModeGoal[data-goal-path]` buttons, `.dashboardModeSession` links, overview session/candidate/memory classes. The DOM-stub JS assertions (~18005–18063) click each summary and expect its section active.
- Swipe vs click: any click on a summary navigates (`dashboard.js` lines 36–38), so a horizontal swipe that ends on a card must not navigate — suppress click after horizontal movement (or an equivalent native mechanism). Tapping must still open the mode, and inner goal buttons/session links keep their behavior.
- Height measuring (if the max() reading is chosen) must re-run on resize/orientation and not fight the mobile horizontal layout; each card on mobile is one swipe-stop wide.
- CSS geometry (equal heights, swipe) is not covered by the HTMLParser/DOM-stub tests; verify in a real browser at mobile and desktop widths on the PR environment (lessons: node-less hosts skip the JS DOM tests). Extend the existing journey test rather than adding a class if structure changes.

Next: orchestrator resolves the two open questions above, then build steps 3–4 in `var/www/static/dashboard.css` (plus `dashboard.js`/`dashboard.jinja2` only if the swipe/click or height mechanism needs them).

## 2026-12-13 — build steps 3–4 (session-model-output branch, critic-approved)

State:
- Orchestrator/critic resolved both open questions: rendered summaries satisfy step 1 (build only steps 3–4; no priorities/rules blocks, session cap unchanged); common height = max(viewport-available height, shortest summary's natural height) with overflow cut off inside the card; mobile = side-by-side snap carousel, one summary in view, swipe must not open the mode.
- Implementing in `magical-masters`: `dashboard.css` (fixed 3-column grid above the mobile breakpoint, `overflow:hidden` + `box-sizing` on cards, `100dvh` min-height fallback line, ≤48rem flex/`scroll-snap` carousel with hidden scrollbar) and `dashboard.js` (`syncOverviewModeHeight` measuring natural heights under temporary `align-items:flex-start`, re-run on resize/orientationchange/fonts-ready and whenever the overview section is shown; touch swipe tracking that suppresses the card click briefly after a horizontal-dominant swipe). Markup/template unchanged, so all walker hooks stay.
- Extending the existing mindmap DOM-stub driver in `MMM/tests.py` (no new test class) with vertical-vs-horizontal swipe and equal-height assertions; CSS geometry still needs a real-browser check on the PR environment (this host has no `node`, so the stub harness skips here).

Next: verify (`manage.py check`/tests), commit follow-up on `session-model-output` in both repos, push; orchestrator syncs the PR environment and checks mobile/desktop geometry and swipe in a browser.

Outcome:
- Built steps 3–4 only, on `session-model-output` in both repos (follow-up commit; no new branch, no PR — orchestrator opens the one root-goal PR). Template/markup unchanged.
- Verified in `magical-masters`: `manage.py check` clean; full suite 263 tests OK, 31 skipped (node absent on this host — the DOM-stub driver additions extending the existing journey test did not execute here). No JS runtime available locally, so the new `dashboard.js` was reviewed against the stub's fake-DOM surface by hand (guarded `window.innerHeight`/`getComputedStyle`/`document.fonts` fallbacks).
- Remaining check (orchestrator, PR environment, real browser): desktop — three summaries equal height ≥ viewport-available, taller content cut inside the card, worst case when the shortest summary exceeds the viewport; mobile width — one summary in view, horizontal swipe snaps to the next without opening a mode (including a swipe starting on an inner goal button/session link), tap still opens, inner controls unchanged; resize/orientation recomputes the common height.

## 2026-12-13 — critic revision: inner-control swipe suppression

State:
- Critic found the card-only suppression insufficient: goal buttons navigate unconditionally and stop propagation (so the card check never runs for them), and session anchors were never `preventDefault`-ed. Revised in `magical-masters` (`dashboard.js`): one shared `consumeOverviewSwipeSuppression()` guard (1s window, clears the timestamp when consumed or expired) now consulted by the goal handler (after its `stopPropagation`), the card handler, and a new capture-phase click guard on `.dashboardOverviewModes` that `preventDefault()`s + `stopPropagation()`s when suppressed — covering anchors in real browsers. `startOverviewSwipe` extracted and also registered on `.dashboardModeGoal` buttons and `.dashboardModeSession` links, so a swipe starting on an inner control is tracked directly (in a real browser it bubbles to the card handler, which then returns early); 48rem + native scroll-snap unchanged.
- Stub driver extended in the same journey test: horizontal swipe fired on a `.dashboardModeGoal` → click stays on overview, subsequent tap opens the goal in the mindmap; horizontal swipe fired on a `.dashboardModeSession` → the container capture click is prevented+stopped and the overview stays, subsequent tap passes the guard unprevented.

Outcome:
- Verified in `magical-masters`: `manage.py check` clean; full suite 263 tests OK, 31 skipped (still node-less here — the extended stub driver did not execute locally; reviewed against the stub surface by hand: capture registration is stored as a plain click handler by the fake DOM, and the inner-control paths exercise the goal-handler guard and the container guard respectively).
- Item 3 of the revised proposal (real-browser geometry/swipe check on the PR environment) is still pending — orchestrator's after PR creation.
