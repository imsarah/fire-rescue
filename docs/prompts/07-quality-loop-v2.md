# 07-quality-loop-v2 — prompt version

> Replacement QUALITY LOOP after reading Qwinty/lace-glove-webgpu PROMPT.md: fresh critic every round, blind A/B against the best so far, lowest-area score sets the round, surprise angles.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 41.

```text
QUALITY LOOP
- TARGET: before stage 4, propose 3 openly licensed photos of a real smoke-filled or fire-damaged hallway (no victims). I pick one as the main target. Use the others only for details.
- Each round, capture the 8 review views, 3 new angles you did not tune for, and a short run of frames while moving. Also measure frame time.
- Use a fresh critic subagent every round. Give it only the captures, the photos, THE BAR and the last defect list. Never tell it what you changed or what you think.
- It scores 1-10 with evidence: fire and smoke, light, hallway and door, apartment and props, gloves and axe, thermal, motion. 5 = good game asset, 7 = good but clearly CG, 9 = could pass for a photo. The lowest score is the round's score.
- Then have it compare new and best captures as unlabelled A and B, in random order. If the new version loses, restore the best one and keep only the parts that clearly helped.
- Keep a full backup of the best version before each round (Git LFS if set up, otherwise a dated project copy). Check I have disk space.
- Fix the 3 most damaging defects per round. If the lowest area doesn't improve for 2 rounds, change the approach instead of tweaking it.
- Log every round in SCOREBOARD.md: what changed, scores, A/B result, keep or undo. List settings already proven so they aren't changed again.
- Aim for 8+, but report honest scores. Stop after each round and wait for my OK.
- Usual giveaways: too clean, repeated props, tiled textures, plastic shine, wrong scale, missing contact shadows, smoke like flat cards, fire that lights nothing, everything equally sharp.
```
