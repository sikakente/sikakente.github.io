---
title: We put secret scanning into our devcontainer image. Then the agents walked out of the container.
topic: ai-infra
summary: AI coding agents don’t stay where your guardrails live. Five places to put them instead.
---

Baking gitleaks into a shared devcontainer used to be enough. Like fitting a smoke alarm in every house before anyone moves in. I rolled it out across 150+ repos.

AI workflows changed that. Tools like T3 Code run Claude Code, Codex and Cursor from one place, on any machine, with a fresh worktree per task. There’s no single house anymore.

And the agent can read your `.env`, write your MCP configs, and run `--no-verify` if you tell it to “just get the commit through”. That’s propping the fire door open because the alarm was annoying.

What works now:

- Guardrails inside the agent: scan before every commit and push, block `--no-verify`, keep it out of `.env`
- Building regulations, not house rules: managed policy nobody can switch off
- Pre-commit hooks are the seatbelt chime, not the seatbelt
- Push protection and CI are the bouncer at the door
- Short-lived credentials are hotel key cards: a lost one stops working at checkout

How’s your team handling this? [Tell me by email](mailto:kenneth.mensah62@gmail.com), or join in [on LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7539095533924044800/).
