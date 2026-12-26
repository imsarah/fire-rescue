# 03-game-design-addendum — prompt version

> Addendum produced after the Squirrel View artifact: game design rules layered on top of the brief.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 31.

```text
ADDENDUM: GAME DESIGN (overrides the brief above where they differ)

- Goal, shown once at the start: "Three people are inside. Bring them out."
- For this slice, build ONE survivor completely. Make survivors data-driven so two more can be added later without new code.
- Thermal is the one special sense. Before I find someone, it reveals body heat. While I'm leading someone, it also shows the cooler, safer way out. Limit it with a short battery that recharges, so I choose when to use it.
- One main threat: flare-ups. Always warn first with sound, smoke pulled toward the source and a brightening glow. I can survive by crouching, backing off or shutting a door. Never kill me without warning.
- Hints: one short line, only when useful, e.g. "T  thermal". Stop showing each hint once I've done it twice. No objective markers or minimap.
- HUD: a small air gauge on the mask edge and small survivor icons that fade when nothing changes.
- Opening: black, breathing, the mask seals, vision clears at the hallway door. Playable within 5 seconds.
- Ending: step into cold night air, the mask comes off, look back at the building, then show people saved, time and best time.
- World: small and dense. Block off the rest of the floor with believable fire damage, not invisible walls.
- Light: only fires near the player cast dynamic shadows. Fake distant fire with cheaper lights and glow.
- Performance: if frame time goes over budget, reduce distant detail and smoke first. Never reduce the thermal view, survivor or nearest fire.

TEST: give the build to someone who has seen no instructions. They should understand the goal within 10 seconds and find thermal within 30. I will run this test; list what to watch for.
```
