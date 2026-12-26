# References this project borrowed from

Three public projects shaped `FIRE_CONTRACT.md`. Each supplied a different thing:
structure, quality control, and proof that code-only assets can work.

## 1. BACKYARD POV — the contract shape

- Repo: https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov
- What it is: a 20-agent Claude Code team built a 60-second first-person Blender film
  (7 h 19 m, ~US$332 of API tokens at Opus 5.6 xhigh). `prompt.md` is the team
  contract the agents share.
- What we copied:
  - **The bar written negatively** ("NOT archviz, NOT a game, NOT a showroom…").
  - **HARD RULE blocks** — what must never happen, one per line.
  - **Gated path** to the expensive work (cheap check → constraint check → freeze →
    preview → launch) → became stage 1–3 STOP, door pilot, one quality round at a time.
  - **Quality loop**: open your own renders, compare with a real reference photo, write
    down the three things that give it away as CG, fix, repeat.
  - **Budgets** (VRAM / seconds per frame) → became triangle, texture and draw budgets.
  - **Numbers from one shared file** (`core/layout.py` → one layout data asset).
  - **"Never claim it works without testing"** and a mailbox/hand-off habit between agents.

## 2. LACE GLOVE — the quality gauntlet

- Repo: https://github.com/Qwinty/lace-glove-webgpu/blob/main/PROMPT.md
- What it is: a photoreal hand in the browser (WebGPU), one target photo, a critic that
  scores every round. The project log reports **16.5 hours and 38 critic rounds** and
  the weakest area still at 7/10 against a 9/10 target — realism is expensive.
- What we copied (prompt version `07`):
  - **One target photo** so "photoreal" has a definition.
  - **A fresh critic every round** that never sees what changed.
  - **Blind A/B** against the best round so far; if the new one loses, restore.
  - **The lowest area sets the round's score** — a great fire can't hide a bad door.
  - **Surprise angles** the work was not tuned for.
  - Its modelling-tools list: **Blender headless** (`-b --python`), **Baku**
    (anomalyco/baku, headless Blender for agents, marked "Not installed") and
    **Sculta** (`npx -y sculta-3d`).
- What we did **not** take: "model everything from scratch with no asset packs" was
  first skipped, then reintroduced deliberately as an override (`09`) and made
  open-source-safe (`10`).

## 3. SQUIRREL VIEW / OUT ON A LIMB — proof code-only games can look real

- Film: https://github.com/Zambrini/squirrel-view-opus-5-6 (MIT) — a 30-second
  1920×1080 film of an oak wood through a red squirrel's eyes, made entirely by code
  (Python/NumPy geometry + textures, Blender Cycles, synthesised sound).
- Browser game: **Out on a limb** by Tom Reilly (three.js, WebGL 2, Claude Opus 5.6),
  shared as the Claude artifact `https://claude.ai/artifact/KMMeVzNbyYqPM8Hqtij85e`.
  It reuses the film's wood (scripts shrink it to ~19 MB), runs ~5M triangles a frame,
  thins leaves with distance, synthesises footsteps/wind/birdsong, and ships a bot that
  plays a whole round as each creature.
- What we copied:
  - **Everything from code** is realistic when the scope is small (one hallway, not a city).
  - **One distance-field function** for all movement/contact.
  - **Asset budget** and **LOD by distance**.
  - **A bot plays the whole game** as the acceptance test.
  - Its load cost is the warning: that game asks for ~450 MB before it starts — an
    apartment should not need that.

## Reading list for the original prompts

- BACKYARD POV contract: `prompts/backyard-pov/prompt.md` (86 lines) + `README.md`.
- Lace glove: `PROMPT.md` (~120 lines) + its experiment log.
- Squirrel View film README and the Out on a limb source (MIT).
