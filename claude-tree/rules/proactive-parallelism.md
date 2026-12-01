# Proactive Parallelism

Fan out whenever a turn holds two or more independent subtasks, each more than one file read. Token cost is not a gate, because Phi runs Max plus API credits and wants speed (2026-11-05). Evidence and worker-prompt structure: `references/proactive-parallelism.md` and `references/orchestration.md`.

## Decision Heuristic

Run this check on every turn. A follow-up on an existing artifact ("also add X") is a new task. Ask: (1) Are there 2+ subtasks? (2) Are they independent, with none needing another's output to start? (3) Is each more than reading one file? (4) Where does each subtask run? Agent count bounds API parallelism, and cores, RAM and GPU memory bound compute. When a subtask trains, simulates or runs test suites, run the inventory in `references/fleet-playbook.md` first and name the host and test command in each agent's prompt. If (1) to (3) hold, spawn agents and say so in one line. A "direct execution" verdict binds only its own turn. This rule overrides the Agent tool's "when in doubt, don't spawn" default.

## Limits and Selection

Up to 6 subagents per message (3-5 for builder and verifier teams). Beyond 6 subtasks, batch into waves and pass context forward. Type and model follow the `/prompt` skill, Step 4: `Explore` only for narrow lookups, `general-purpose` for anything that interprets, `sonnet` for judgment, `haiku` only for deterministic lookups, `inherit` for orchestration. Partition research and audit work by file group, repo or source.

## Skill Suggestion

Suggest a matching gestalt skill and do not auto-invoke it: `/investigate` for "why does X" or tracing, `/discuss` for a trade-off, `/fix` for 3+ independent fixes, `/build` for building from a spec. A `/skill` token typed inside a request is an invocation.

## When Not To, and Synthesis

Do not parallelize sequential dependencies, a single simple step, or work that needs interactive input between steps. After all agents return, merge findings into one view, resolve conflicts, present one result, and act on findings yourself or via a second wave.
