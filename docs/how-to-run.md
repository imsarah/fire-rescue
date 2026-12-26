# How to run this yourself

What you need, and the exact commands. Two setups work: Claude Code **on the same
PC as Unreal** (simplest), or Claude Code on a Linux box reaching Unreal over a
tunnel (what this project does).

## You need

- **Unreal Engine 5.9** project from the First Person template, with plugins
  **ModelContextProtocol** and **AllToolsets** enabled (Editor → Edit → Plugins, restart).
  The editor listens on `http://127.0.0.1:8000/mcp`.
- **Claude Code CLI** (v2.1.358 or newer — older builds don't know Opus 5.6) logged in
  with your Claude subscription: run `claude` once and finish the login.
- **Blender 5.3** (only from stage 4 on) if you want headless prop modelling.
- **Git + Git LFS** if you want the open-source release workflow in the contract.

Check the editor endpoint — you should see 405, not a timeout:

```bash
curl -i http://127.0.0.1:8000/mcp
# HTTP/1.1 405 Method Not Allowed
```

## Register the Unreal MCP server with Claude Code

```bash
claude mcp add --transport http --scope user unreal http://127.0.0.1:8000/mcp
claude mcp list      # unreal ... connected
```

## Run the prompt (stages 1–3 first)

```bash
cd fire-rescue
claude --version                                   # 2.1.358+
claude -p "$(cat FIRE_CONTRACT.md)" \
  --model opus --effort medium \
  --allowedTools "mcp__unreal__list_toolsets,mcp__unreal__describe_toolsets,mcp__unreal__describe_tools,mcp__unreal__call_tool,Read,Write,Edit,Glob,Grep,Bash,Task" \
  --output-format text > run_stage123.out 2>&1
```

- `--model opus` = **Opus 5.6** on CLI 2.1.358+; `--effort medium` is the setting the
  prompt was written for.
- `--allowedTools` grants the four Unreal meta-tools, local file tools, Bash (for
  headless Blender / Python), and `Task` (the critic subagent later).
- The contract stops by itself: after the 8 review-camera screenshots (stage 3), after
  the door pilot (stage 4), and after every quality round (stage 6).

## If Claude Code is not on the Unreal PC (this project)

The Unreal PC opens an outbound SSH tunnel; nothing is exposed inbound:

```powershell
ssh -N -o ServerAliveInterval=30 -R 18766:127.0.0.1:8000 -R 18765:127.0.0.1:8765 user@your-host
```

Then on the Linux side add the MCP server as
`claude mcp add --transport http --scope user unreal http://127.0.0.1:18766/mcp`.
Keep the PowerShell window open. The PC must not sleep.

## What you should see (stage 1–3)

- `PLAN.md` — one-page plan: GPU, Blender path, disk, the architecture blueprint.
- `PROGRESS.md` — updated after every stage (contract's `USAGE` rule).
- `shots/` — 8 PNG review cameras: entrance, mid-hallway, up at the smoke, thermal,
  door close-up, door breaking, apartment, survivor.
- A final report: what works, what is untested, what to test by hand, the model list
  ranked by screen time, and 3 candidate reference photos for the visual target.

Then the user: picks the target photo, approves the model list, and says "go" for
stage 4 (door pilot).

## Files in this folder

| File | What it is |
|---|---|
| `FIRE_CONTRACT.md` | the prompt (final version, 11.5 KB) |
| `PLAN.md` / `PROGRESS.md` | written by Claude during the run |
| `shots/` | review-camera screenshots |
| `run_*.out` | raw Claude Code output of a run |
| `docs/` | prompt history, references, progress log, this guide |
| `BRIEF.md` | an earlier, three.js browser version of the idea (not used) |
