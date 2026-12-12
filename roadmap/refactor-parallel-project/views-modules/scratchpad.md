# Scratchpad — views-modules

## 2026-12-12 — built in magical-masters main (d4def11, a868f90)

- State: `MMM/views.py` and `MMM/battle_services.py` are gone. The view modules are `board_views`, `challenge_views`, `collection_views`, and `demo_views`. The logic modules are `battle_rules`, `board_presentation`, `play_cookies`, `session_preferences`, `collection`, `challenges`, and `demo_flow` (extended). URL names and paths are unchanged.
- Shared seams: `battle_rules.run_enemy_phase` (bot turn + round advance; used by the board view and the API board state), `take_board_action` (init + focus slot + action; board view and API), `game_seat`, `game_started`, `hand_game_cards`, and `board_presentation.game_board_cards`.
- Decisions: pk lookups (`Game.objects.get`) stay in views and are not switched to 404s, so behavior is unchanged. `boardAction` refreshes game and participant after the action instead of re-entering `viewBoard`. The dead `session['plays']` write was dropped.
- Known nuance: on a bot-turn exception the API now advances the round before the 500, matching the HTML board.
- Open: `scripts/pr_environments.py` AREA_RULES still lists `MMM/views.py` and `MMM/battle_services.py` (scripts/ was off-limits this session).
- Verified: check, makemigrations --check, 262 tests green; runserver + client flow played an anonymous bot game from Play → challenge confirm → draw/end-turn/enemy phases → result page, with no 500s.
- Next: consolidate into lessons once the fresh-game parity goal accepts it.
