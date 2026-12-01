# Rule Origins

The always-loaded rules have a 40,000-byte budget (`tests/test_skill_metadata.py`). This file holds the origin record of each rule whose history was moved out of the rule text on 2026-11-22. The text below is word for word what the rule held. It loads only when read.

## hemingway-voice

Instituted by Phi 2026-09-27 on the assignment-3 deck: "remember that you use semi colons and fragmented clauses too much. remember use my hemingway voice. full but short and concise sentences with simple language", then "remember that anti-clause heavy language and prefer the hemingway voice across the board as a rule".

## overleaf-pull-first

Instituted by Phi 2026-10-22 after a session built and tested edits on a fetched side copy instead of merging, and was about to push it: "always pull and merge from overleaf first when editing. literally we need a rule for that."

## no-silent-deferral

Instituted by Phi 2026-08-29 after a session parked agent-doable items as "queued" without asking.

## no-hard-wrapping

the-relevant-entry records the same one-paragraph-one-line habit in the user's own manuscript prose; the mismatch shows when generated text is pasted beside his.

## Recorded elsewhere

The `no-unverified-claims` incident (a `SendMessage` that returned `success:true`, reported as "dispatched — it'll work through the list", which never arrived, 2026-08-31) is in `references/no-unverified-claims.md`. The email rule's verification draft `r885562470957368793` (2026-09-08) is in `references/email-composition.md`.

## spawned-work-uses-prompt-skill

Instituted by Phi 2026-12-01: "its sessions and agents should always reference / use the prompt skill and its associated skills and rules to amximize parallelizism, efficiency, effectiveness, while sharing resources", then "that rule should be remembered in gestalt and applied for all sessions spawned from another session and all sub agents of sessions and their sub agents". Subagents do not inherit rules files, so the brief and the embedded Standard Block are the only places a spawned worker sees the rule.
