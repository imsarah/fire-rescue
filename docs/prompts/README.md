# Prompt history — index

Every version of the prompt that produced `FIRE_CONTRACT.md`, in the order it was
written. Each file says what changed and why; the prompt text is in a ```text block
you can copy straight into Claude Code.

| # | File | What it is |
|---|------|------------|
| 01 | `01-first-ue-prompt.md` | First UE 5.9 grey-box prompt (one hallway, thermal, breakable door) |
| 02 | `02-lead-developer-contract.md` | Rewrite after reading BACKYARD POV: contract, THE BAR, stages, STOP, quality loop |
| 03 | `03-game-design-addendum.md` | Addendum: game design rules after the Squirrel View reference |
| 04 | `04-merged-prompt.md` | Everything merged into one prompt (stages 1–7, critic scoring) |
| 05 | `05-usage-addendum.md` | Subscription addendum: PROGRESS.md, stop after each round |
| 06 | `06-blender-headless-addendum.md` | Headless Blender for props from stage 4 |
| 07 | `07-quality-loop-v2.md` | Replacement QUALITY LOOP after Lace glove: fresh critic, blind A/B, weakest-area score |
| 08 | `08-full-prompt-fab-assets.md` | Full prompt while Fab/CC0 background assets were allowed (later replaced by 09) |
| 09 | `09-override-all-assets-by-claude.md` | Override: every model and texture made by Claude, max 20 models, door pilot |
| 10 | `10-override-open-source.md` | Override: open-source release rules (MIT + CC BY 4.0, no template dependency) |
| 11 | `11-final-prompt.md` | **The final prompt** (= `../FIRE_CONTRACT.md` at the repo root) |

## Reading order

1. Skim `01` and `02` to see how the contract shape appeared.
2. Read `07` — it is the quality system that matters most.
3. Use `11` (or `../FIRE_CONTRACT.md`) if you are starting your own project.

## How the versions relate

`09` and `10` are *overrides*: they were pasted after the full prompt (`08`) and win
over anything above them. `11` folds all overrides into one clean prompt and replaces
every earlier version.
