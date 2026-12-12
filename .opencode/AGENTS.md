# .opencode guidance

## Agents
- Agent definitions in `.opencode/agents/` evolve cleverly: every engineering pass leaves the file smaller and more effective, never merely longer. Three levers, in order of preference — point the agent at local context it reads itself at runtime (repository files, entry points, existing agents) instead of inlining facts; extract stable know-how the agent needs only sometimes into skills in `.opencode/skills/` that load on demand; delete instructions that no longer earn their tokens. An agent file is done evolving when it works optimally in regards of quality, time and minimal token usage. Small is the outcome of clever evolution, not a target reached by cutting substance.
- Agent bodies reference skills, docstrings, and exemplars instead of restating their content inline.
- An agent's permissions list exactly the resources its workflow touches; no wildcard grants on narrowly scoped agents.
- When an orchestrator does substantive, judgment-heavy editing work, it delegates it to a dedicated subagent and verifies the result.
- A subagent never blocks on the user: no user is present on the hosted environment, so a `question` call hangs or wastes the run. Every agent that can run delegated (`mode: subagent` or `mode: all`) denies the `question` action in its permissions and instructs instead: decide per its own instructions, or stop and state the open question with its options in the final report to the parent. Only a `mode: primary` chat agent may ask.
- OpenCode registers every Markdown file in `.opencode/agents/` as an agent definition, so only agent definitions go there — guidance for this directory lives in this file instead.
