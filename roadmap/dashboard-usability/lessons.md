# Dashboard usability lessons

## 2026-11-28 — Dashboard usability implementation

- Under Jinja2 `StrictUndefined`, macros do not inherit request context; pass required values such as CSRF tokens explicitly as macro arguments.
- Django's messages context processor overwrites a template context key named `messages`; use a distinct key such as `sessionMessages` for application data.
- Dashboard artifact reads and writes resolve against `settings.WORKING_REPO`; validate paths against that configured repository
- The OpenCode session summary query uses SQLite JSON1 functions and window functions; it requires SQLite 3.25 or newer.
- For session history, constrain lookup by both session ID and keep session data read-only.

## 2026-11-29 — Dashboard redesign

- A description-less container directory is not a mindmap goal; splice its listed children beneath the nearest goal ancestor to preserve the visible hierarchy.
- Reordering subgoal entries permutes the existing `- [ ]`, `- [x]`, or `- [~]` lines in place, preserving every other byte of the description file.
- Accept a `size: N` annotation only when N is an integer of at least 1; strip prose while retaining it in the editable raw description.
- no DOM-stub run can ever check dashboard JavaScript collection, layout, and drag-order logic without a real browser. It never suffices I'm relation to real rendered end-to-end coverage. Real end to end tests is the only tests we want.
- Keep the dashboard overview information-light and link to more detailed pages.

## 2026-11-29 — mindmap browser-DOM fix

- Close every attribute a Jinja conditional opens: a `{% if %}` Python's lenient html.parser silently tolerates it, so rendered-markup walker tests alone cannot catch it. Never rely on unit tests!!!!!!!
- Assert browser-facing markup only with a real live end to end test ( not old mistakes like `_BrowserDom` in `MMM/tests.py`).


## 2026-11-29 — memory-and-candidate-priorities

- A done root's 'Sessions:' attribution follows the `size: N` annotation convention: exactly one standalone line is honored and stripped from shown prose while the edit form's textarea keeps the raw text; a duplicate or empty line is invalid, keep the screen decluttered.

## 2026-11-29 — dashboard-overview

- Summarize work in progress as top-level streams with descendant counts — "N subgoals underway, M delivered", momentum-first, bounded with an explicit "… and N more" 

## 2026-12-06 — manual-cleanup-reverted-by-test-fix

- The user's manual commits (`f989d2d` "manual cleanup after AI slop explosion", `4e09b39` "more cleanup + failing test fix?") deliberately removed the `gh_executable()` test seam. The failing dashboard test was the *expression of that intent* — not a bug. An agent session treated it as breakage and reverted the cleanup by restoring the seam and re-wiring the fake CLI (`7a2482d`), overwriting a deliberate user decision. Never "fix" a failing test whose failure a recent user-authored commit plausibly caused by reverting the commit: per the user's same-day direction, a failing test after manual user commits is likely the faulty one — fix it yourself by updating the test to match the user's change.
- Before restoring anything a cleanup removed, read the cleanup's diff and assume it was intentional: "cleanup" commits answer an earlier overbuild (an "AI slop explosion" — reams of narration docstrings, speculative seams, redundant helpers). Re-adding removed abstractions un-undoes the user's own work and relabels it as regression — the cleanup's diff is also what tells you what the surviving tests should now assert.
- An agent must never decide that the user's own just-pushed commits are the mistake. Where the user's change and a test conflict, the user's change wins by default — reconcile it yourself by updating the test to match the change, and ask for the user's comment before updating the test only when 100% certain the test is more important than the intention.
- Pipeline change owed: authorship and intent awareness — commits by the user (manual, same-day, imperative wording like "cleanup"/"fix?") must gate what agents may revert; a test failure against a user-authored HEAD marks the test as likely faulty and the agent's fix updates the test, a user ask being reserved for the 100%-certain case that the test matters more than the intention.

## 2026-12-12 — improving-page

- Mirror a section's editing by reusing its markup and JS, not by changing it: the improving page has planning's two-pane layout (compact `.dashboardEntryRow[data-entry]` rows beside a `detail_pane` macro `<aside class="dashboardGoalDetail">`), and both use `enableOrdering()` in `dashboard.js`, which works on any `.dashboardEntryLayout`; planning's `#mindmap` markup and JS stayed byte-identical.
- Keep bodies out of section text: one JSON payload `#dashboardEntryDetails` (`dashboard_data.entry_details()`, kind file/candidate/idea with name, path and editable text) sits outside every section, and the pane holds one form per kind (`saveFile`, `saveCandidateText`, `saveUserIdea`), of which the JS shows the matching one; `?saved=<path>` reopens the edited row.
- A rule drop renumbers every rule `N..1` top to bottom (`dashboard_data.save_rule_order`), rewrites only rules whose strictness changed, and logs each one's next version in `rules.md`, so `check_rules.py` stays valid; equal strictness levels survive only until the first drag.
- Priority is position: a rule's strictness is its position in the rules list, and an accepted candidate gets the strictness of its position in its own `candidates.md` (`len(candidates) - index`). A candidate drag is a reorder inside one `candidates.md`, never a route through `saveGoalOrder`.
- Accept and deny stay direct actions (user decision: "Keep direct actions"); only a refusal starts a prompt. `_apply_candidate_selection()` rejects an empty selection or a candidate the page does not show with a 400 (there is no candidate text to carry), applies the rest in page order through `accept_candidate()` / `deny_candidate()`, and starts one agent session per refused candidate carrying the admin's choice, the reason, the path and the text.
- Blocked controls are rendered disabled server-side with a title giving the reason, and the JS switches them to an enabled label plus a count; a control that needs no selection (the memory critic button) renders enabled with every path in a hidden input, so it works without JS and the JS only narrows the label and the paths to the selection.
- The dashboard follows files instead of owning state: an idea leaves the page when the started agent removes its entry from `roadmap/ideas.md`, and a running conversion is found by matching the session title (`Idea: <title>`) against running sessions, as the critic button does.
- A one-click remove needs no confirmation when every removal is a pushed commit through `commit_dashboard_edit` ("Dashboard: remove idea '<title>'"); `removeUserIdea` shares `saveUserIdea`'s request gate and author check, and the snapshot copy under `roadmap/attachments/` is kept.
- Extend the one improving end-to-end test and its walkers (`_DashboardEntryWalker` reads the payload before walking, `_DashboardOrderLists` reads the ordering lists) instead of adding test classes; `RULES_CHECK_SCRIPT` belongs in `SCAFFOLDING_TOOLS` so the fixture repository carries the check script.
- Entry keys collide on duplicates: two candidates with the same name in one `candidates.md` share one checkbox, and two ideas with the same heading share one conversion marker.
- On a host without a `node` binary, 31 tests skip and the dashboard JavaScript stays unexecuted; drag, the enable-on-select switching and the critic label switch need a browser check on the PR environment.
- When a goal's text contradicts the code (a "fix" of behavior that does not exist, or working direct actions to be replaced by agent prompts), the descriptions are written to keep the user-visible outcomes and the contradiction goes to the user before building.

The following notes are very bad and should be investigated and improved so that no other agent will ever produce such bad "lessons" ever again. Tests should not be encouraged at all, and only end-to-end tests are valid in the entire codebase:
## 2026-12-13 — session-model-output

- Live OpenCode stores assistant output separately from the message rows: `session_message.data` content is empty and the `session_part` table (ordered by `ordinal` within each message) carries text/tool/reasoning JSON in the same shape embedded parts used — read parts from there and reuse the existing part shaping.
- A fixture that embeds parts in the message passes while the real detail page shows assistant headers with no output: mirror the live shape in `_fake_opencode_db` (probe session's parts in `session_part`, message content empty), keep other sessions embedded to prove the per-message fallback, and treat a database with no `session_part` table as having no recorded parts, never an error.
- Keep the part text bound (`MESSAGE_TEXT_CHARS=4000`) when sourcing output from `session_part`: tool parts contain whole file reads, so sourcing them unbounded would dump files onto the page.
- A tool part can record `state.error` instead of `content`; surface the recorded error message (or a plain string error) after input/output inside the same bound, or an errored tool shows only its input. Reasoning parts with empty text (encrypted-only) render nothing — the template already skips them.
- The embedded-only assumption also lived in the other session readers, not just the detail page: the listing summary excerpts and the parked-question linking needed the same `session_part` sourcing (embedded piece guarded by the absence of a recorded part for that message; parked linking reads the last message's recorded part texts before the embedded fallback), each tolerating a missing table.

## 2026-12-13 — dashboard-overview steps 3-4

- Step 4's resolved reading: the common height is `max(viewport-available height, shortest summary's natural height)` with overflow cut off inside the card (`overflow:hidden`); above the breakpoint a fixed three-column grid, at `≤48rem` a flex `scroll-snap` carousel with one summary in view and a hidden scrollbar, `100dvh` with a fallback line. Natural heights are measured under a temporary `align-items:flex-start` and re-measured on resize, orientation change, fonts-ready, and whenever the overview section is shown.
- The already-rendered summaries were accepted as satisfying step 1: build only steps 3-4 — no priorities or rules-status blocks added, and the operational session cap (4) unchanged.
- Swipe suppression must cover the inner controls, not only the card: goal buttons navigate unconditionally and stop propagation (so a card handler never runs for them) and session links are never `preventDefault`-ed. One shared suppression guard (1s window, cleared when consumed or expired) is consulted by the goal handler, the card handler, and a capture-phase container click guard that prevents and stops the click, and swipe tracking is also registered on the inner goal buttons and session links; a tap still opens the mode or control.
- Markup stayed unchanged so the walker hooks (`data-section`, goal buttons, session links) hold, and the DOM-stub swipe/equal-height assertions extended the existing journey test rather than a new test class — but on this node-less host they did not execute (suite: 263 OK, 31 skipped); the new JS was reviewed by hand against the stub's fake-DOM surface (guarded `window.innerHeight`/`getComputedStyle`/`document.fonts` fallbacks). The DOM-stub driver additions first execute where `node` exists.
- Open pre-merge gate: the real-browser visual check was NOT performed — the deployment agent has no browser tooling (PR environment `https://mm-pr-2.paintedpillars.com/MMM/` is ready and smoke checks pass). Still owed before merge: geometry (three summaries equal height at least the viewport-available height, taller content cut inside the card, worst case when the shortest summary exceeds the viewport), the 768/769px boundary around the 48rem breakpoint, a swipe starting on an inner goal button or session link not opening a mode while a tap still does, resize/orientation recomputing the common height, and session detail rendering.
