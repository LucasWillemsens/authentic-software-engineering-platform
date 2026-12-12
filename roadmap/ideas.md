## Bug reports

It should be easy to report a bug / post a user note on any page. This is then picked up by the agent loop with context of the page to create a pr comment if it is on a test branch or a potential goal in the relevant place. When a user creates this, there should always be created an addition in the new ideas file with a compact reference to files / URLs with the agent created comment or goal: This should be an admin level setting

## Back button position

Back button should always be on the bottom of the page, potentially out of screen. It should be at the bottom even when vertical scrolling is available. At the moment, it ends up in the middle of the page when you scroll down sometimes

## User info

On the MMM pages, the user menu should be tiny by default, only showing the hambuger menu button and the corner of the user profile. When pressed, it opens up to the current size.

## Ideas

Add a link in the user menu, which opens a modal where user can report a bug or create / edit an idea, same as on the improving page. Just like a bug report should, the idea stores the url and state snapshot of the gamestate when the idea / bug is written for context. This snapshot should include a copy of the source html of the page on time of creating the idea / bug. Open ideas on that page are also shown in the modal so they can be edited easily. All user ideas are shown in the improving page and can be edited there as well. Ideas of other users are not shown in the modal to other users. Admin sees all ideas on the improving page

## Operational

Open changes on main (the output of git status in the root directory), should be on the left side of the page next to running sessions, which should both be moved to the top of the page.

It should also be easy to merge pull requests and redeploy to prod from here, this should not involve agents and just rely on pure scripts to minimize token usage. Open pull requests should be mentioned under sessions on the bottom of the page, including github links.

Steering should be on the side and take up less space on the page. It can take up the side next to send a prompt. It should be 1/3th of the screen next to a 2/3th prompt textbox.

## Agent tool usage

Don't let agents manually fetch git history, provide a script / tool to get a small summary. Only used if actually necessary. We should check agents script / tool usage in general because I think there is a lot of blocked calls / redundant calls that should be fixed. Might be required to scale up the models so they perform better with the prompts we already have. Rules like no code comments are very often ignored and entire books are written in comments, just look at my latest manual AI slop explosion fix for evidence of this

## Resolved question: "dicht1" in "onclick: schakelaar 1 / dicht1" (board buttons) means SchakelaarDicht1 — button-click pool is Schakelaar1 + SchakelaarDicht1, user-confirmed 2026-12-06.
## while dragging a card, it should not be zoomed into anymore
