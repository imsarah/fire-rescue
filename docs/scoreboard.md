# SCOREBOARD

Each round: 8 fixed review cameras, a fresh critic that is never told what changed, blind A/B against the best version so far.
Scale: 5 = good game asset, 7 = good but clearly CG, 9 = could pass for a photo. The lowest area is the round's score.
Motion is not scored: Loop A uses the fixed cameras only.

| Round | Fire+smoke | Light | Hallway+door | Apartment+props | Gloves+axe | Thermal | Survivor | Round score | A/B |
|---|---|---|---|---|---|---|---|---|---|
| Stage 5 (baseline) | 6 | 5 | 5 | 4 | 2 | 4 | 1 | **1** | - |
| A1 Survivor | 6 | 6 | 6 | 6 | 5 | 3 | 5 | **3** | won, **kept** |
| A2 Sofa, first try (r2) | 6 | 5 | 5 | 5 | 4 | 3 | 4 | **3** | lost by a hair, **redone** |
| A2 Sofa, second try (r2b) | 6 | 5.5 | 4.5 | 6.5 | 4 | 2.5 | 5 | **2.5** | won, **kept** |
| A3 Walls (r3) | 6 | 6 | 6 | 6.5 | 4 | 3 | 4.5 | **3** | won, **kept** |
| A4 Thermal (r4) | 6 | 6 | 6 | 6.5 | 4 | 6 | 4.5 | **4** | won, **kept** |
| A5 Axe + glove (r5, r5b) | 6.5 | 6 | 6 | 6.5 | 6 | 4.5 | 4.5 | **4.5** | won, **kept** |
| A6 Survivor pose (r6) | 6 | 6.5 | 6 | 6.5 | 5.5 | 5 | 5 | **5** | narrow win, **kept** |
| A7 Thermal door + lens (r7) | 6 | 6 | 6 | 6.5 | 5 | 5 | 4 | **4** | narrow win, **kept** |
| A8 MakeHuman survivor, first try (r8c) | 6 | 6 | 6 | 6.5 | 5.5 | 5 | 3.5 | **3.5** | lost (90% sure), **being redone** |
| A8 second try, hood (r8d) | 6 | 5 | 6 | 6 | 5 | 3 | 4 | **3** | lost (80% sure), **being redone** |
| A8 third try, taller, face shaded (r8e) | 6 | 6 | 6 | 6 | 5 | 3 | 3 | **3** | lost (90% sure), **waiting for the user** |
| A9 MakeHuman survivor restaged (r9b) | 6.5 | 7 | 6.5 | 6.5 | 5.5 | 6 | 5.5 | **5.5** | won (60% sure), **kept, new best** |
| A10 Bigger worn axe, baggy glove, folded sleeve (r10c) | 6.5 | 7 | 6.5 | 6.5 | 6 | 5.5 | 5 | **5** | won (68% sure), **kept, new best** |
| S1 Survivor's face covered (r11b) | 6.5 | 6.5 | 6.5 | 6.5 | 5 | 5 | 5.5 | **5** | won (60% sure), **kept, new best** |
| S2 Axe steel (r12) | 6.5 | 6.5 | 6.5 | 6.5 | 5.5 | 5 | 5 | **5** | narrow win (57% sure), **kept, new best** |
| S3 Broken plaster holes (r13) | 6.5 | 6.5 | 7 | 6.5 | 5.5 | 6 | 5 | **5** | won (62% sure), **kept, new best** |
| S4 Cooler colour grade (r14b) | 6 | 6 | 6.5 | 6.5 | 5 | 5.5 | 5 | **5** | lost (62% sure), **undone** |
| S5 Smooth shadow edges (r15) | 7 | 6.5 | 6.5 | 6.5 | 5 | 5.5 | 5 | **5** | won (62% sure), **kept, new best** |

The baseline was scored by the same blind critic as A1.

## A1 - Survivor (2026-12-25)
- Changed: new survivor. Clothed body with hands, real blanket from a cloth simulation, sits sheltering in the closet, gets up when led (6 morph targets, `RiseSeconds`). Flat case and box as a seat, faint warm rim light and floor bounce in the closet.
- NOT a clean one-change round: turning on morph support meant rebuilding the shared prop material (M_FR_Prop), and that brought back proper colour on every prop (axe, sofa, doors, extinguisher, clothes). The saved stage 5 version showed them as glossy black. Why it was broken is not known. Much of the gain outside the survivor comes from this.
- Also changed on request: dark outline on HUD text. The hint was always "T"; the only "R" in the HUD is "R again" on the end card. The T was hard to read over bright debris.
- Critic, worst first: survivor's covered face and stiff hands; thermal figure too small and bell-shaped, grey castle-shaped fire over the axe; axe paint too red and clean; ruler-straight wall drips; stair-stepped plaster holes; doorway fire flat; not lived-in; exposure.
- Bot run after the change: win, 37.7 s, 1 flare taken, largest survivor gap 226 cm (was 152; they stand up first).

## A2-A7 (2026-12-25, 07:28-08:03; written up afterwards from that run's own log and critic reports)
Scores are from a different fresh critic each round, so +/-1 between rows is noise; the A/B result is the reliable part.
- A2 Sofa: rebuilt with cloth-simulated cushions, piping, burnt to springs at one end. First try lost (melted, lumpy). Second try: firmer cushions, visible stripes. r2b was judged against r1.
- A3 Walls: straight full-height drips replaced by a few short wandering ones; soft ragged soot edge; plain paint. Gotcha: rebuilding the soot layer (fr_71) cuts it out of M_FR_Prop and turns props glossy black, so fr_71 now rebuilds that too.
- A4 Thermal: new shader. Surface temperature round the fires, warm door gaps, soft body warmth drawn from joints under the blanket, narrower lens, no fire shape over the axe.
- A5 Axe + glove: darker chipped red, forged lugs, worn bevel, creased leather glove. r5 was an unjudged intermediate capture.
- A6 Survivor: forearm across the face, one fist holding the blanket. The critic still saw a mannequin.
- A7 Thermal: patchy heat leaks at the door, softer optics, ThermalZoom 1.35 -> 1.75.
- After A7: bot win 37.3 s, 0 flares, survivor gap 224 cm. Map saved. Backups loopA-r0..r7 on the PC (r7 = best).
- Started and dropped: a softer-blanket survivor build. Never imported; the MakeHuman decision replaces it.

## A8 - MakeHuman survivor, first try (2026-12-25)
- Changed: MakeHuman person (sweater, trousers, shoes, bob hair), skeletal clips Shelter/Rise/Idle/Follow with cross-fades, looks up when found, sits on the floor; closet seat removed; thermal body heat follows the real joints.
- Review camera 8 pitch changed once, -8 to -19 degrees, because the person now sits on the floor.
- Tests: bot win 37.4 s, survivor gap 233 cm, 1 flare taken; fail and restart pass; frame median 9.4-11.0 ms, worst p95 12.4, max 13.1; GPU median 7.9-9.2.
- Blind critic preferred the OLD survivor: new one has helmet-like hair, a doll face, a small body, and a lump in thermal. The old sculpt is not coming back (user decision), so the second try covers head and face with the blanket as a hood and thins the thermal limbs.

## A8 - second try (r8d)
- Changed: blanket worn as a hood, blanket bones fitted to the cloth's facing direction (no black patches), thinner thermal limbs, in-view thermal fixed.
- Tests: bot win 37.5 s, 0 flares, survivor gap 211 cm; fail and restart pass. Frame time not re-measured since r8c.
- Blind critic again preferred r7: doll face, child-size body, stiff hands; thermal figure "a tiny stick-figure bug". Old survivor scored only 5 for both.
- Third try: taller person, head lowered so the hood shades the face, soft uneven body heat through the door.

## A8 - third try (r8e)
- Changed: taller person, hood shades the face, softer uneven heat through the door.
- Tests: bot win 37.8 s, 1 flare taken, survivor gap 221 cm; fail and restart pass; frame median 9.2-11.5 ms, worst p95 12.9, max 18.7 (one spike, door view); GPU median 8.0-9.3.
- Blind critic preferred r7 for the third time: smooth egg-shaped hood, doll hands, tube legs, dark ball at the elbow; thermal "a dot on a stick". r7's survivor and thermal still scored only 5.
- Lost 3 of 3, so no more tweaking of this approach. r7 stays the best scored version; r8e stays in the project because the user chose MakeHuman and rejected the sculpt. The user decides.

## A9 - MakeHuman survivor restaged (r9, r9b)
- Changed: sits on two stacked travel cases, turned 26 degrees away, bigger and thicker blanket, fists inside it, dimmer closet bounce (0.20 -> 0.13 cd, on the user's request for more shadow); full, warm limbs through the door in thermal. r9 = same with thinner thermal limbs, never judged.
- Cause of the old "egg" hood: the blanket's rest shape was taken from the standing pose and heavily smoothed. Now it comes from the seated pose, and the cloth is pushed outside the sweater on every frame.
- Camera 8 not touched: it is still at -19 degrees (r7 was shot at -8), so the closet framing differs between the two sets.
- Tests: bot win 37.1 s, 0 flares, survivor gap 225 cm; fail and restart pass. Frame median 11.5-14.0 ms, worst p95 16.5, max 17.6 (single frames over budget); GPU median 8.5-10.0. That is slower than r8e; re-measure before trusting it, the PC had just been in use.
- r7 scored by the same critic: thermal 5, survivor 5, rest equal.
- Critic, worst first: hard wedge of hair over the face and one sliver of hand; toy-like axe; door breaks into even slats; stair-stepped holes; flames are soft overexposed sheets; round glow on the closet wall without a source.

## A10 - axe and gloves (r10, r10b, r10c), from USER_FEEDBACK.md items 5-6
- Changed: axe head about 1.5x thicker with real dents and nicks, most paint worn off to pitted, sooty steel, handle a quarter thicker with cuts and aged wood, axe 8% larger overall; glove 27% larger with loose folds and no padded finger segments; coat sleeve with deep folds. The sleeve is part of the glove model, so it changed in the same round.
- r10 (too red, looked melted) and r10b (steel too pale) were steps on the way and were never judged.
- Tests: bot win 37.6 s, 1 flare taken, survivor gap 211 cm; fail and restart pass. Frame median 11.1-11.6 ms, worst p95 13.6, max 14.4; GPU median 8.5-10.0. The slow readings after A9 were interference.
- r9b scored by the same critic: gloves+axe 5, light 6.5, rest equal.
- Critic, worst first: wedge of hair, waxy face and hand stub (08); axe like clay, no ground bevel or metal glint (05); door breaks into even planks (06); stair-stepped holes (03); thermal figure an even white mannequin (04); doorway flame cut straight, one orange tone (02).

## Stage 6, S1 - survivor's face (r11, r11b)
- Changed: damp cloth over nose and mouth (contract: face covered), hair cut above the brow, hands deeper in the blanket. r11 had a red stripe across the cloth, never judged.
- Tests: bot win 37.1 s, 0 flares, survivor gap 228 cm; fail and restart pass. Frame time not re-measured this round.
- r10c scored by the same critic: survivor 4.5, rest equal.
- Critic, worst first: survivor still a dressed mannequin; axe like clay, blunt edge; stair-stepped holes; thermal figure evenly white and sharp; door breaks into flat strips; orange speckle on the closet door's light edge.

## Stage 6, S2 - axe steel (r12)
- Changed: bare steel is properly metallic and dark, ground cutting bevel, fewer nicks, calmer surface. Same size.
- Tests: bot win 37.6 s, 0 flares, survivor gap 218 cm. Fail and restart not re-run (axe model only). Frame median 10.2-11.6 ms, worst p95 13.6, max 15.5; GPU median 8.6-10.0.
- r11b scored by the same critic: gloves+axe 5, rest equal.
- Critic, worst first: survivor's face a smooth mask, all cloth one grey; thermal figure ball head and tube limbs; glove looks like pale stone; door breaks into tidy planks; stair-stepped holes; doorway flame a flat sheet, one orange tint.

## Stage 6, S3 - plaster holes in wall and ceiling (r13)
- Changed: hole rims follow the true broken outline instead of the 1 cm grid, thicker crumbled edge, no loose floating chips, laths uneven. Shared code in kit_common.py.
- Tests: bot win 37.5 s, 0 flares, survivor gap 209 cm. Fail, restart and frame time not re-run this round.
- r12 scored by the same critic: hallway+door 6, light 7, rest equal.
- Critic, worst first: survivor still a game character; axe and glove look sculpted, glove like stone; door breaks into flat hanging planks; jagged speckled shadow line on the closet door (08); thin flames in the apartment; embossed paint blisters.

## Stage 6, S4 - colour grade (r14, r14b): LOST, undone
- Tried against the "all-orange" complaint: fire light (255,175,104), smoke glow (1,.46,.185), white balance 5200. r14 was stronger (4700, saturation .93): pinkish flames, blue entrance, never judged.
- The critic called it sepia and dusty and preferred the old fire colour, yet still lists "one orange hue" as a defect of the winner. Part of the loss was a grainy shadow in view 02, which is not the grade's fault. Worth ONE retry on top of S5, changing only the smoke glow.
- fr_83_grade.py now holds the winning (old) values and can be run any time.
- Tests on r14b: bot win 37.0 s, fail and restart pass.

## Stage 6, S5 - smooth shadow edges (r15)
- Changed: shadow rays per local light 8 -> 16, samples per ray 4 -> 8 (DefaultEngine.ini; old file in Backups/2026-12-25/DefaultEngine_before_shadows.ini). Removes the speckled orange edge.
- Tests: bot win 37.6 s, 1 flare, survivor gap 212 cm. Frame median 10.9-12.8 ms, worst p95 14.5, max 14.7; GPU median 8.6-11.2 (about 1 ms more).
- r13 scored by the same critic: fire+smoke 6.5, light 6, rest equal.
- Critic, worst first: survivor's grey wrap and tube legs; axe swollen, glove like cracked stone; door breaks into tidy strips; transparent flames in the apartment; thermal mannequin; flat near door.

## Stage 6, S6 - door break (r16b; r16 invalid)
- Changed: every door piece gets its own push, scatter and spin on the last hit; one strip stays hanging.
- r16 was captured in a 1280x720 play window (the PC restart had reset it), so its blind win (70%) does not count. Repeated at 1080p as r16b.
- Blind A/B at 1080p: LOST overall by a hair (critic 58% sure of r15), but "door breaking: clearly better". The loss came from view 02 (flame frame, light on the near door), captured before the door is touched and not affected by this change: the fire flickers, so two captures of the same build differ. Rule applied: keep only the part that clearly helped, which is the whole change. KEPT.
- Scores r16b: fire+smoke 6, light 6.5, hallway+door 6.5, apartment+props 6.5, gloves+axe 4.5, thermal 5, survivor 5. Round score 4.5. r15 by the same critic: fire+smoke 6.5, light 7, rest equal.
- Tests: bot win 37.3 s, 0 flares, survivor gap 238 cm; fail and restart pass. Frame 1080p median 9.7-11.5 ms, worst p95 13.1, max 15.1; GPU median 8.4-11.1.
- Not done this round: the contract's 3 untuned angles and the motion frames (not done in earlier stage 6 rounds either).
- Critic, worst first: survivor's hood, face cloth and shoulders one grey material; axe like clay, glove like cracked stone; thermal figure a small even mannequin; see-through flames in the apartment; near door in view 02 a smooth slab.

## Stage 6, S7 - brown leather glove (r17b): WON, kept
- Changed: glove leather is really brown, more matte, seams and folds shallower (stacked ridges looked like rock). Glove material tint (.34,.40,.50); the coat sleeve shares it and is less cream.
- r17 with the old tint came out bright orange, close to bare skin; never judged.
- From this round on the critic also gets the target photo and the last defect list, and is told that flame shape differs between any two captures.
- Critic 70% sure. Scores: fire+smoke 6.5, light 7, hallway+door 6.5, apartment+props 6.5, gloves+axe 5 (r16b: 4), thermal 5, survivor 4.5. Round score 4.5.
- Tests: bot win 37.5 s, 0 flares, survivor gap 222 cm; fail and restart pass. Frame 1080p median 9.3-11.5 ms, worst p95 13.5, max 15.0; GPU median 8.4-10.9.
- Critic, worst first: survivor's hood, face cloth and shoulders one grey knit; axe head lumpy, no forged edge; thermal figure even and too sharp through the door; door still tall strips, one square-cut block, even chips; see-through apartment flames; green door in view 01 too clean.

## Stage 6, S8 - survivor's cloth colours (r18b): WON, kept
- Changed: face cloth has its own material (grubby linen), sweater dull rust, trousers slate, blanket dirty wool with big stains. Same shape and clips.
- r18 had a pure red sweater and pure blue trousers; muted by material tint, never judged.
- Critic 60% sure (survivor alone 85%). Scores: fire+smoke 6.5, light 7.5, hallway+door 6.5, apartment+props 6.5, gloves+axe 5.5, thermal 5.5, survivor 6 (r17b: 5). Round score 5.5.
- The door breaks differently every time, so r17b's door looked better this time (70%) although nothing about it changed.
- Critic, worst first: door pieces square-ended strips and one tilted block; axe head like clay, no forged cheeks; survivor's face a smooth mask, hood and shoulders one cloth; thermal figure too even and readable; see-through apartment flames; green door in view 01 too clean.
- Tests: bot win 37.1 s, 0 flares, survivor gap 226 cm; fail and restart pass. Frame 1080p median 10.9-12.1 ms, worst p95 14.5; one single frame of 18.1 (hallway fire view), over the 16.7 budget; GPU median 8.4-11.0.

## Stage 6, S9 - thermal figure through the door (r19b): WON, kept
- Changed: behind the shut door the body is a soft union of wide, overlapping heat (one huddled shape, uneven outline, hot head, faint legs) instead of separate tubes. In plain view nothing changed.
- r19 (only softer numbers) still looked like a stick figure; never judged. Lesson: change the shape, not the brightness.
- Critic 88% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 5, thermal 6.5 (r18b: 3.5), survivor 5. Round score 5.
- Critic, worst first: axe head like clay, bulging eye, no ground edge; survivor's face covering moulded, hood and shoulders one cloth; door in tall flat boards; see-through apartment flames; green door in view 01 too clean; glove ridges look carved.
- Tests: bot win 37.0 s, 0 flares, survivor gap 229 cm; fail and restart pass. Frame 1080p median 11.0-12.1 ms, worst p95 13.5, max 15.8; GPU median 8.4-11.0. In thermal: median 11.5-11.9, max 15.5, no slower than the normal view.

## Stage 6, S10 - forged axe head (r20b): WON, kept
- Changed: flat cheeks, squared tight collar, crisp corners, a ground bevel that catches the lamp, less stucco-like paint relief. Same overall size.
- r20 (first pass) still had soft corners and a black bevel; never judged.
- Critic 85% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6.5 (r19b: 5), thermal 7, survivor 5.5. Round score 5.5.
- Critic, worst first: survivor's moulded face cloth and one-piece hood; door in flat boards, identical chips; see-through apartment flames; axe edge chalky and ragged, even pitting; glove grooves look carved; green door in view 01 too clean.
- Tests: bot win 37.9 s, 1 flare taken (48.6 air left), survivor gap 215 cm; fail and restart pass. Frame 1080p median 9.5-12.0 ms, worst p95 13.5, max 14.0; GPU median 8.5-11.0.

## Stage 6, S11 - denser flames (r21): LOST, undone
- Tried: opacity up to nearly solid in the flame core, glow down about 20%, so the fire hides what is behind it.
- Critic 54% sure of the old version, a coin flip; fire+smoke 7 for both and "see-through" still listed for both. Nothing clearly helped, so the old flames were restored.
- Lesson: the flat cards in front of the fuel are the problem, not their opacity. Next try should place flames among and behind the debris (several smaller cards at different depths) and char the wood inside them.
- Tests while it was in: win, fail and restart pass; frame time within budget.

## Stage 6, S12 - aged paint on the neighbours' and inner doors (r22b): WON, kept
- Changed: sooty water runs, grime round the knob and near the floor, faded uneven coats, a few chips. Old flames (r20b) restored first.
- r22 had chips all over in one even pattern; dropped, never judged.
- Critic 80% sure. Scores: fire+smoke 6.5, light 7, hallway+door 7 (r20b: 6), apartment+props 6.5, gloves+axe 5.5, thermal 7, survivor 5. Round score 5.
- Critic, worst first: survivor's moulded face cloth, cap-like fringe, one-piece hood; door in flat boards; glove looks carved, one tone; axe edge chalky; see-through apartment flames; green door in view 01 still a little uniform.
- Tests: bot win 37.5 s, 1 flare taken, survivor gap 220 cm; fail and restart pass. Frame 1080p median 10.0-12.1 ms, worst p95 13.6, max 16.1; GPU median 8.4-10.9.

## Stage 6, S13 - looser face cloth (r23): REJECTED by eye, undone, never judged
- Tried: more smoothing, more offset, deeper folds, longer cloth. The nose and lip shape is gone, which is right, but the chin pokes through the cloth.
- Next try: keep this shape (tools/blender/unused/prop_human_loosecloth.py) and push every cloth point at least 6 mm outside the skin after smoothing. Move or drop the breath stain: it did not show.
- Previous survivor restored from Saved/FR_Work/human_r22, checked again in r24.

## Untested views, checked for the first time (r25: same build as r22b)
- Survivor walking (fr_98): sees the player, gets up, follows, closest approach 80 cm. Weak: a faint grid pattern on the hood when close, clearest in thermal.
- Motion (fr_99, new): walk bob about 3 per second at 200 cm/s = two per stride; pitch and roll nearly still (0.08 degrees). First critic score for motion: 7.
- fr_99 also captures 3 untuned angles; blind.py now puts these and the 9 moving frames in every A/B set.

## Stage 6, S14 - torn door pieces (r26): WON, kept
- Changed: every break tears in three plies on its own line, slanted ends with fibres, tapering uneven cuts, chips of three kinds (needles, flakes, chunks). prop_door.py; import with fr_70b (meshes only).
- Critic 68% sure (door break "clearly"). Scores: fire+smoke 7, light 7.5, hallway+door 7 (r22b: 6.5), apartment+props 6.5, gloves+axe 6, thermal 7, survivor 5.5, motion 6.5 (r22b: 7, from one turning frame that was probably caught at another speed). Round score 5.5.
- Critic, worst first: face cloth a moulded shell, hood and shoulders one cloth; glove carved, one tan tone, no seams or soot; axe edge chalky; flames see-through, fuel barely charred; two full-height slabs still standing left and right in the doorway; floor pattern repeats and looks stamped (n2, m6).
- Tests: bot win 37.5 s, 0 flares, survivor gap 221 cm; fail and restart pass. Frame 1080p median 11.3-12.0 ms, worst p95 13.7, max 14.9; GPU median 8.3-10.9.

## Stage 6, S15 - hanging face cloth (r27): WON, kept
- Changed: the towel over nose and mouth is now generated as a hanging sheet (convex outline of the head at every height, hangs from the nose tip, folds only outwards), rigid on the head bone. No lips, no chin, no skin poking through; checked sitting, rising, walking and in thermal (r27_survivor).
- Critic 80% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 5.5, thermal 7, survivor 6 (r26: 5), motion 6.5. Round score 5.5 (now gloves+axe).
- Critic, worst first: flames see-through over pale, uncharred wood (m9); glove one tan tone, carved; hood, shoulders and coat one dark cloth; axe edge chalky band; two full-height slabs left in the doorway; floor stamp repeats (n2, m6).
- Tests: bot win 37.5 s, 1 flare taken, survivor gap 230 cm; fail and restart pass. Frame 1080p median 10.9-12.2 ms, worst p95 13.8, max 15.0; GPU median 8.4-10.8.

## Stage 6, S16 - soft, sooty glove (r28b): WON, kept
- Changed: finger creases wide and shallow instead of carved, soot worked into fingertips and knuckles, thin seams. r28 had stitches smeared into wide teeth where a finger runs parallel to the seam; masked, never judged.
- Critic 70% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 6 (r27: 5), thermal 7, survivor 5.5, motion 6.5. Round score 5.5.
- Critic, worst first: fuel wood pale and unburnt, flames show through; survivor one smooth cloth; axe edge chalky; full-height slab in the doorway; floor stamp; glove without stitching or cuff now looks like a bare grey hand.
- Tests: bot win 37.5 s, 0 flares, survivor gap 220 cm; fail and restart pass. Frame 1080p median 10.1-12.1 ms, worst p95 14.0, max 15.0; GPU median 8.4-10.9.

## Stage 6, S17 - burning timber (r29): WON, kept
- Changed: the fuel wood has its own material MI_FR_Timber (Kind 6 in M_FR_Surface): black cracked char, pale ash on top, glowing cracks that follow each fire's real strength (MPC FireA/FireB). First try glowed on the side-branch walls too (they share MI_FR_Char) and was too fine; never judged.
- Critic 88% sure. Scores: fire+smoke 7 (r28b: 6), light 7.5, hallway+door 7, apartment+props 7 (r28b: 6.5), gloves+axe 5, thermal 7, survivor 5.5, motion 6.5. Round score 5.
- Critic, worst first: glove a bare grey hand; survivor one smooth cloth; axe edge chalky, pitting sculpted; ember veins too even, should gather at edges and undersides, little ash; floor stamp; full-height slab in the doorway. Also red glowing specks on scraps far from the fire (n1, n2).
- Tests: bot win 37.0 s, 0 flares, survivor gap 234 cm; fail and restart pass. Frame 1080p median 10.2-12.1 ms, worst p95 14.0, max 15.6; GPU median 8.3-10.9.

## Stage 6, S18 - two-tone glove, ground axe edge (r30): WON, kept
- Changed: glove with black reinforced knuckles and fingertips on dark brown leather, stitched panels, ribbed cuff; axe bevel is clean satin steel instead of a chalky band. First pass: bevel too metallic went black in the game, leather still skin-coloured; never judged.
- Critic 80% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6 (r29: 5), thermal 7, survivor 5.5, motion 6.5. Round score 5.5.
- Critic, worst first: survivor's hood, shoulders and coat one smooth surface; glove palm and wrist still skin-like; ember veins like lava; floor stamp; axe pitting sculpted; one tall strip left in the doorway.
- Tests: bot win 37.5 s, 0 flares, survivor gap 220 cm; fail and restart pass. Frame 1080p median 10.5-11.5 ms, worst p95 13.4, max 14.6; GPU median 8.3-10.5.

## Stage 6, S19 - woven plaid blanket (r31): WON, kept
- Changed: new blanket normal map (the old one was an aliased weave: that was the grid pattern on the hood), twill, slubs, felted wear, soft folds, woven cross-bands. Textures only (`bl.py start human fit tex`), shape and clips unchanged. First try had creases like cracked stone; never judged.
- Critic 72% sure (survivor alone 90%). Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6, thermal 7.5, survivor 6.5 (r30: 5.5), motion 7. Round score 6 - first time every area is at 6 or more.
- Critic, worst first: hood and shoulders still one dark mass, smooth trousers; axe pitting sculpted, glove palm skin-like; embers like lava, little ash; floor stamp; straight strip in the doorway; sofa too clean beside the fire.
- Tests: bot win 37.5 s, 1 flare taken, survivor gap 231 cm; fail and restart pass. Frame 1080p median 10.6-12.0 ms, worst p95 13.5, max 14.5; GPU median 8.3-10.6.

## Stage 6, S20 - floor without the stamp (r32): WON, kept
- Changed: the "floral stamp" was the fine noise repeating every 19 cm in the ash and damp masks. Each tile now takes its own spot and direction in the noise; ash and damp run on across the joints. M_FR_Surface, Kind 1.
- Critic 80% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7 (r31: 6), apartment+props 6.5, gloves+axe 5.5, thermal 7, survivor 5, motion 6.5 (r31: 6). Round score 5. (This critic scored survivor and glove lower than the last one for the same assets, in both versions.)
- Critic, worst first: survivor a CG mannequin, smooth trousers; axe and glove sculpted; embers like lava; sofa clean beside the fire; straight plank in the doorway; blistered paint inflated, chips evenly scattered (01, n1).
- Tests: bot win 37.5 s, 0 flares, survivor gap 228 cm; fail and restart pass. Frame 1080p median 10.7-11.9 ms, worst p95 13.6, max 15.0; GPU median 8.3-10.5.

## Stage 6, S21 - dead char, ash, glow underneath (r33): WON, kept
- Changed: MI_FR_Timber glows mainly on undersides and in a few spots, most of each beam is dead black char with grey ash; floor scraps only glow right beside the fire (no more red specks in n1, n2).
- Critic 68% sure (fire 80%). Scores: fire+smoke 7 (r32: 6.5), light 7.5, hallway+door 6.5, apartment+props 6.5, gloves+axe 5.5, thermal 7, survivor 4.5, motion 7. Round score 4.5: this critic is harsher on the survivor, which is identical in A and B.
- Critic, worst first: survivor a mannequin (hood and shoulders one dark mass, trousers smooth tubes); axe pitting embossed, handle dents carved, glove wrist skin-brown; blistered paint inflated and chips evenly scattered (01, n1); sofa clean beside the fire; straight plank in the doorway; ember speckle still a little even.
- Tests: bot win 37.0 s, 0 flares, survivor gap 229 cm; fail and restart pass. Frame 1080p, first run: one 17.4 ms frame and p95 16.2 in the door view (GPU unchanged at 8.3), over the 16.7 budget; repeated: median 10.7-11.6, worst p95 14.0, max 15.5.

## Stage 6, S22 - survivor's trousers and hood (r34): WON, kept
- Changed: trousers with modelled folds (stacked on the shoe, bunched behind the knee, dragged from the kneecap), own crease normal map, pale rubbed knees and dusty hems; blanket with a sewn-on binding along the hood edge, slumped folds round the neck, lighter dry hood over darker shoulders; hands less bright. First tries: neck folds as printed rings, trousers striped, then too pale; never judged. Mesh 82k tris (was 79k).
- Critic 80% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 6, thermal 7, survivor 6 (r33: 5), motion 7. Round score 6.
- Critic, worst first: survivor still posed, flat face mask, no readable hands, shoulders one smooth dark mass; axe pitting embossed, wrist skin-brown; sofa clean beside the fire; blisters inflated, chips evenly scattered; straight plank in the doorway; ember patches even, flame core flat cream.
- Tests: bot win 37.9 s, 1 flare taken, survivor gap 204 cm; fail and restart pass. Frame 1080p median 11.0-11.6 ms, worst p95 14.0, max 15.7; GPU median 8.3-10.6.

## Stage 6, S23 - worn axe steel and black suede glove (r35): WON, kept
- Changed: axe pitting is flat staining in a few worn places instead of even embossed relief, shallower handle dents; glove heel, wrist and thumb saddle are stitched black suede instead of plain brown leather, cuff starts closer to the hand.
- Critic 85% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 7 (r34: 5.5), thermal 7, survivor 5.5, motion 6.5. Round score 5.5 (survivor, identical in A and B).
- Critic, worst first: survivor posed, flat mask, no hands, smooth dark shoulders; sofa clean beside the fire; blisters inflated, chips even; flame core flat cream, embers even; straight plank in the doorway; axe handle a little clean, soft edges.
- Tests: bot win 37.5 s, 1 flare taken, survivor gap 215 cm; fail and restart pass. Frame 1080p median 9.6-11.6 ms, worst p95 13.0, max 13.5; GPU median 8.3-10.5.

## Stage 6, S24 - flat walls with clustered paint losses (r36): WON, kept
- Changed: the puffy blisters were modelled relief on a 1 cm grid in prop_wall.py; now almost flat, and the damage is in the material with sharp edges. Paint comes off in a few wall-sized bad zones with small flakes round the big losses and a slightly lifted rim; plain dirty paint in between. First try had zones too small, still evenly scattered; never judged.
- Critic 70% sure. Scores: fire+smoke 7, light 8, hallway+door 7.5 (r35: 6.5), apartment+props 6.5, gloves+axe 7, thermal 7.5, survivor 5.5, motion 7. Round score 5.5 (survivor, identical in A and B).
- Critic, worst first: survivor posed, flat mask, no hands, smooth dark shoulders; sofa clean beside the fire; flame core flat cream, embers even; straight plank, pieces like cut-outs with a pale rim; axe handle clean; plaster debris bright flat polygons without dust. The lower green wall is now slightly too clean.
- Tests: bot win 37.0 s, 0 flares, survivor gap 235 cm; fail and restart pass. Frame 1080p median 10.5-11.7 ms, worst p95 13.3, max 14.5; GPU median 8.5-10.7.

## Stage 6, S25 - scorched sofa (r37): WON, kept
- Changed: scorch and smoke film fading across the whole seat, holes from falling embers with brown rims, ash on top, darker arm, cushions sag instead of being plump (prop_sofa.py). First build had a clean arm and foam poking through the seat; never judged.
- Critic 80% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7 (r36: 6), gloves+axe 6.5, thermal 7, survivor 5, motion 7. Round score 5 (survivor, identical in A and B).
- Critic, worst first: survivor posed, flat mask, no hands, smooth dark shoulders; plaster debris bright flat polygons without dust; flame core flat cream, embers even; straight plank, pieces with an even pale rim; axe head edges soft, handle clean; sofa scorch a little uniform.
- Tests: bot win 37.5 s, 0 flares, survivor gap 204 cm; fail and restart pass. Frame 1080p median 10.5-12.0 ms, worst p95 13.4, max 15.7; GPU median 8.5-10.7.

## Stage 6, S26 - all door boards fall (r38): LOST narrowly, undone
- Changed: the tall plank right of centre is piece 13, the top of the latch side, which the script left "hanging" although nothing holds it; it now falls with the others, and pieces 3 and 11 get a harder push (fr_73 numbers only). A first try with pieces 3 and 11 alone did not remove it.
- Critic: 53% for the old version, "effectively a tie". Scores equal in every area (fire+smoke 6.5, light 7.5, hallway+door 6.5, apartment+props 6.5, gloves+axe 6.5, thermal 7, survivor 4.5, motion 6.5). It did note that the tall straight plank is clearest in the old version and the pale rim weaker in the new one, but the new strips look parallel and floating.
- Old break restored. The new one is kept in tools/unreal/unused/fr_73_s26_all_boards_fall.py. Win, fail and frame time not run on it.
- Next idea: hang piece 13 from the frame at an angle, touching the jamb; break it shorter; darker, less even rim on all pieces (prop_door.py).

## Stage 6, S27 - survivor's hand and shoulders (r39): WON, kept
- Changed: the fists now hold the blanket shut from outside its edge, so a hand is visible, sootier skin; drape folds from the neck over the shoulders (geometry and normal map), lighter shoulders so the plaid carries up to the hood. First pass showed only a pink sliver of hand; never judged.
- Critic 72% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 6.5, thermal 7.5, survivor 5.5 (r37: 4.5), motion 7. Round score 5.5.
- Critic, worst first: face a flat mask under a dark band, no eyes or skin; plaster debris clean flat polygons; door remnants like cut-outs, straight plank on the right; flame core flat cream, embers even; hand small and pale, no clear wrist; sofa leathery, right arm smooth.
- Tests: bot win 37.9 s, 1 flare taken, survivor gap 207 cm; fail and restart pass. Frame 1080p median 10.5-13.0 ms, worst p95 15.5, max 16.5 (mid-hallway, GPU unchanged at 10.8); under the 16.7 budget, but higher than r37's 13.4 / 15.7: measure again.

## Stage 6, S28 - dirty floor rubble (r40): WON, kept
- Changed: debris has its own material MI_FR_Rubble (Kind 7 in M_FR_Surface: old paint on some faces, chalky broken sides, soot and dust), 230 crumbs gathered round the larger pieces, more low ash drifts, fewer big pieces (prop_debris.py).
- Critic 88% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7 (r39: 6), apartment+props 6.5 (r39: 6), gloves+axe 6.5, thermal 7, survivor 4.5, motion 7 (r39: 6.5). Round score 4.5 (survivor, identical in A and B; the last critic gave the same model 5.5).
- Critic, worst first: survivor's face a flat mask, no eyes or skin; hand small and pale, stiff pose; door remnants like cut-outs with an even pale rim, straight plank; flame core flat cream, embers even; sofa evenly brown, right arm a smooth tube; dust mounds smooth like sand.
- Tests: bot win 37.5 s, 0 flares, survivor gap 208 cm; fail and restart pass. Frame 1080p, two runs: median 9.9-12.0 ms, worst p95 14.1, max 16.1 and 15.0; GPU median 8.5-10.9. So the 16.5 ms peak in S27 was noise.

## Stage 6, S29 - survivor holds the wet cloth to the mouth (r41): WON, kept
- Changed: the right hand now follows the head and presses the cloth over nose and mouth in all four clips, the left holds both blanket edges (prop_human.py: FISTS, HB). The contract says "no visible face", so the earlier critics' wish for eyes and skin was not followed; the brief now tells critics the covered face is by design.
- Critic 85% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 7, thermal 7.5, survivor 6.5 (r40: 5), motion 7. Round score 6.5.
- Critic, worst first: door remnants flat boards with an even pale rim, right plank straight; survivor's hand waxy without knuckles or nails, hood a neat shell, trousers and shoes like soft clay; sofa uniform brown, right arm a tube; dust mounds like sand; flame core flat cream, embers even; closet clothes plain folded sheets, suitcase a smooth box.
- Tests: bot win 37.0 s, 1 flare taken, survivor gap 228 cm; fail and restart pass. Frame 1080p median 11.2-12.0 ms, worst p95 15.2, max 17.3 (one frame in the door view, over the 16.7 budget; GPU there 8.8 max, so not rendering); GPU median 8.5-10.8.

## Stage 6, S30 - door breaks lower on the latch side (r42b): WON, kept
- Changed: latch-side board breaks at 1.58 m so only a jagged stump stays up, five pieces are twisted about their own centre as the blow lands, uneven dark torn-wood rims (prop_door.py BRK, fr_73 WRENCH, fr_71 RIM). First pass r42 still had boards standing straight; never judged.
- Critic 68% sure (one capture of a break that varies is limited proof). Scores: fire+smoke 7, light 7.5, hallway+door 7 (r41: 6.5), apartment+props 6.5, gloves+axe 7, thermal 7.5, survivor 5.5, motion 6.5. Round score 5.5 (survivor, identical in A and B).
- Critic, worst first: survivor's hand waxy, trousers and shoes like clay; square saw-cut tops on some boards; closet clothes plain sheets, suitcase a smooth box; dust mounds like sand; flame core flat cream, embers even; sofa one brown, right arm a tube.
- Tests: bot win 38.0 s, 1 flare taken, survivor gap 217 cm; fail and restart pass. Frame 1080p median 10.6-12.5 ms, worst p95 15.2, max 20.3 (one frame in the apartment, game thread; GPU there 10.7 max); GPU median 8.5-10.9.

## Stage 6, S31 - flames with structure (r43b): WON, kept
- Changed: eight small flames at other depths among the fuel (fr_72b, run after 72 and before 41), main flames slightly smaller, and rising darker gaps in the flame body with a less cream core (fr_71 FL). First pass r43 had curtain-like vertical streaks and flames burning on bare floor; never judged.
- Critic 60% sure, flicker may explain part of it. Scores: fire+smoke 7 (r42b: 6.5), light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 7.5, thermal 7, survivor 5.5, motion 6.5. Round score 5.5 (survivor, identical in A and B).
- Critic, worst first: survivor's hand smooth, trousers and shoes like clay; square board tops; dust mounds like dunes; closet clothes plain sheets, suitcase a smooth box; in n1 small flame tips float unattached, flame base still pale, embers even; sofa one brown, right arm a tube.
- Tests: bot win 37.6 s, 1 flare taken, survivor gap 217 cm; fail and restart pass. Frame 1080p median 10.6-12.1 ms, worst p95 14.0, max 16.3; GPU median 8.5-10.9.

## Stage 6, S32 - survivor's hand, trousers and shoes (r44b): WON, kept
- Changed: skin creases and knuckles as relief with soot in the lines, worn corduroy trousers (2K), darker shoes with relief from their own map (prop_human.py textures, trouser_maps; fr_76). Mesh now 79,184 triangles, under the 80k limit. First pass r44 had the shin too pale; never judged.
- Critic 80% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 6, gloves+axe 7, thermal 7, survivor 6 (r43b: 5), motion 6.5. Round score 6 (survivor, apartment).
- Critic, worst first: broken boards with flat square tops; loose flame tips without fuel (n1), pale flame base; closet clothes plain sheets; trouser ribs very even, shoe without clear laces, no nails; sofa one brown, right arm a tube; dust mounds like sand.
- Tests: survivor seen sitting, rising, following and in thermal (r44b_survivor); bot win 37.5 s, 0 flares, gap 218 cm; fail and restart pass. Frame 1080p median 11.0-12.2 ms, worst p95 14.1, max 15.6.

## Stage 6, S33 - door tears off below its top rail (r45): WON, kept
- Changed: the "sawn plank" tops were the door's own clean top edge on every falling board. The top rail now stays jammed in the frame with a torn lower edge (part of piece 01, no collision) and all falling boards end in fibres (prop_door.py: extra BRK entry per column, RAIL).
- Critic 80% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7.5 (r44b: 6.5), apartment+props 6.5, gloves+axe 7, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: small triangular flame tips float in rows (n1; caused by S31); closet clothes smooth sheets, suitcase a plain box; trouser ribs even, shoe without laces; dust dunes; sofa one brown, arm a tube; wall hole in n3 shallow, green paint edge evenly scalloped.
- Tests: bot win 37.5 s, 1 flare taken; fail and restart pass. Frame 1080p median 11.0-12.0 ms, worst p95 14.3, max 15.5; GPU median 8.4-10.8.

## Stage 6, S34 - small flames rooted on the fuel (r46): WON, kept
- Changed: the raised small flames from S31 floated as cut-off triangles in the look-back view; all eight now start at the floor, closer in and wider (fr_72b positions, fr_41 sizes).
- Critic 70% sure. Scores: fire+smoke 7 (r45: 6.5), light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 7, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: closet clothes like curtains; dust mounds melted-looking (n1, 02); wall hole shallow, laths and backing share one crack texture, green paint edge evenly scalloped (n3); trouser ribs even, shoe without laces, suitcase a box; sofa one brown, arm a tube; flame base pale, small separate cut-outs remain at the right (n1).
- Tests: bot win 38.0 s, 1 flare taken; fail and restart pass. Frame 1080p median 11.3-13.1 ms, worst p95 15.5, max 20.8 (one game-thread frame at the door).

## Stage 6, S35 - real clothes and suitcase in the closet (r47): WON, kept
- Changed: collars, cuffs, creased sleeves, checked, striped and ribbed cloth, a fibre suitcase with strap, latches, corner caps and scuffs, texture 2K (prop_closet.py).
- Critic 90% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7 (r46: 6.5), gloves+axe 7, thermal 7, survivor 6.5 (r46: 6), motion 7. Round score 6.5 (survivor).
- Critic, worst first: wall hole a shallow relief, laths and backing share one stone-like texture (n3); dust mounds melted-looking (n1, 02); trouser ribs even, shoe without laces, no nails; sofa one brown, arm a tube; green paint edge evenly scalloped (n3, m7); flame base pale, small tufts at the right (n1).
- Tests: bot win 37.0 s, 0 flares; fail and restart pass. Frame 1080p median 11.2-12.5 ms, worst p95 14.9, max 15.6.

## Stage 6, S36 - wall holes with depth, hand-brushed paint edge (r48b): WON, kept
- Changed: unlit black void behind the hole (M_FR_Void; a dark lit panel still looked like stone), dry-wood laths (MI_FR_Lath), more laths missing and skewed (prop_wall.py, fr_75); the green paint edge wanders slowly instead of in 5 cm waves (fr_71). First pass r48 had no visible depth; never judged.
- Critic 90% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7.5 (r47: 6.5), apartment+props 7 (r47: 6), gloves+axe 7, thermal 7.5, survivor 6.5, motion 7. Round score 6.5 (survivor).
- Critic, worst first: dust mounds melted-looking (n1, 02); trouser ribs even, shoe a lump without laces, no nails; sofa one brown, arm a tube; flame base pale, small tufts (n1), separate soft columns (m9); laths flat clean strips, plaster rim thin (n3); sleeve smooth and inflated, door spikes alike (06).
- Tests: bot win 38.1 s, 1 flare taken; fail and restart pass. Frame 1080p median 11.4-11.9 ms, worst p95 14.6, max 16.5.

## Stage 6, S37 - gritty plaster dust (r49): WON, kept
- Changed: the ash drifts are low and lumpy with broken edges that thin out, instead of smooth mounds (prop_debris.py drift()).
- Critic 85% sure. Scores: fire+smoke 7, light 8, hallway+door 7.5 (r48b: 7), apartment+props 7 (r48b: 6.5), gloves+axe 7, thermal 7.5, survivor 6.5, motion 7. Round score 6.5 (survivor).
- Critic, worst first: trouser leg an evenly ribbed tube, shoe without laces; laths flat clean strips, plaster rim paper-thin (n3); sofa one brown, arm a tube; sleeve inflated, row of similar door spikes (06); flame base pale, blocky tufts (n1); dust still a little like wet sand.
- Tests: bot win 37.5 s, 1 flare taken; fail and restart pass. Frame 1080p median 10.9-11.5 ms, worst p95 13.5, max 15.1.

## Stage 6, S38 - faded striped sofa with a creased arm (r50): WON, kept
- Changed: green, cream and rust stripes so that cloth, scorch and char separate under orange light; slack creases and a torn dip on the right arm (prop_sofa.py).
- Critic 80% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 7 (r49: 6.5), gloves+axe 6.5, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: trouser leg an evenly ribbed tube, shoe without laces or sole; sleeve a smooth inflated volume (06); flame base pale, blocky tufts at its right (n1); laths flat, plaster rim paper-thin (n3); dust like dimpled wet sand; torn door edge a row of similar spikes.
- Tests: bot win 37.5 s, 0 flares; fail and restart pass. Frame 1080p median 10.0-11.9 ms, worst p95 13.1, max 19.0 (one frame at the door).

## Stage 6, S39 - worn, uneven corduroy (r51b): WON, kept
- Changed: trouser ribs finer, broken up and rubbed flat in patches (prop_human.py trouser_maps, textures only). First pass r51 had lost nearly all ribs; never judged.
- Critic 65% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6.5, thermal 7, survivor 6.5 (r50: 6), motion 6.5. Round score 6.5 (gloves+axe, survivor, motion).
- Critic, worst first: sleeve a smooth swollen volume (06); torn door edge a row of similar spikes (06); laths flat, plaster rim without thickness (n3, 02, 07); flame base pale, blocky tufts (n1); shoe without laces or sole, trouser leg without knee or ankle folds (08); dust like dimpled wet sand (n1, 02).
- Tests: bot win 37.6 s, 1 flare taken; fail and restart pass. Frame 1080p median 11.4-12.0 ms, worst p95 14.0, max 15.1; GPU median 8.5-10.7.

## Stage 6, S40 - turnout-coat sleeve with buckled folds (r52): WON, kept
- Changed: the smooth tube is now a slimmer canvas sleeve with sharp crossing folds, a slightly bent arm, two stitched seams, a dark forearm patch, soot and wet blotches (prop_glove.py sleeve(), cloth()). Glove model 78,456 tris (first try 99k, thinned).
- Critic 68% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 6.5 (r51b: 5.5), thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: fringe of similar spikes on the torn door (06); laths flat, plaster rim without thickness (n3, 02, 07); flame base pale with square tufts (n1); dust like wet sand (n1, 02); trouser leg a tube, shoe without laces or sole (08); sleeve still bulky, seams not readable under motion blur (06).
- Tests: bot win 37.5 s, 1 flare taken, gap 220 cm; fail and restart pass. Frame 1080p median 11.0-12.1 ms, worst p95 14.4, max 15.9; GPU median 8.5-10.7.

## Stage 6, S41 - boards snapped under the top rail (r53): WON, kept
- Changed: the row of similar hanging spikes was the lower edge of the jammed top rail plus about 40 equal fibres per board. Now each board breaks in blunt steps at its own height, with one long splinter, a few short ones and only stray fibres (prop_door.py railbrk(), fibres()).
- Critic 75% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 6.5 (r52: 6), apartment+props 6.5, gloves+axe 6.5, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: sleeve still smooth and inflated in the blurred swing (06); flame base pale, square tufts (n1); laths flat, rim like a paper cut-out (n3, 02, 07); shoe without laces or sole, trouser leg a tube (08); dust like dimpled wet sand (n1, 02); torn boards show little thickness or pale fresh grain, fine teeth left on the right stump (06).
- Tests: bot win 38.0 s, 1 flare taken, gap 204 cm; fail and restart pass. Frame 1080p median 11.5-12.0 ms, worst p95 14.2, max 16.0; GPU median 8.5-10.7.

## Stage 6, S42 - wall holes with snapped laths and a crumbling rim (r54): WON, kept
- Changed: laths are individually split strips with real thickness, uneven width and jagged snapped ends; the coarse first coat of plaster sticks out past the finish coat as a broken step (prop_wall.py lath(), undercoat()).
- Critic 68% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7 (r53: 6.5), apartment+props 7 (r53: 6.5), gloves+axe 6.5, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: sleeve a smooth tube in the blurred swing (06); flame base pale, square tufts (n1); shoe without laces or sole, trouser leg a cylinder (08); dust like dimpled wet sand (n1, 02); thin dark wire-like line along the hole's rim, laths still look flat close up (n3); torn boards thin as paper (06).
- Tests: bot win 38.1 s, 1 flare taken; fail and restart pass. Frame 1080p median 10.5-11.5 ms, worst p95 13.4, max 18.5 (one game-thread frame at the door).

## Stage 6, S43 - flames that keep their colour at the base (r55b): WON, kept
- Changed: near the fuel the flame is thin orange tongues with dark gaps, near flames now cover the ones behind instead of adding their light (that sum was the pale sheet), feet of the cards are ragged (fr_71, M_FR_Flame). First pass r55 (colour only) was still pale; never judged.
- Critic 78% sure. Scores: fire+smoke 7.5 (r54: 6.5), light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6.5, thermal 7, survivor 6.5, motion 7. Round score 6.5 (gloves+axe, survivor).
- Critic, worst first: sleeve a smooth inflated tube (06); dust like dimpled wet sand (n1, 02); laths flat (n3, 02, 07); shoe without laces, trouser leg a tube (08); fine teeth on the right door stump, thin boards (06); one small blocky flame tuft at the right (n1).
- Tests: bot win 37.0 s, 0 flares, gap 237 cm; fail and restart pass. Frame 1080p median 10.5-11.9 ms, worst p95 14.1, max 15.0.

## Stage 6, S44 - shoes with laces, toe cap and sole (r56b): WON, kept
- Changed: the punched brogue pattern is replaced by a painted-in-3D leather shoe: crossed laces with eyelets over a dark tongue, stitched toe cap, walking creases, welt and rubber sole, dark sock (prop_human.py shoe_maps(), textures only). First pass r56 was far too pale (looked like bare skin); never judged.
- Critic 75% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 6.5, thermal 7, survivor 6.5 (r55b: 6), motion 7. Round score 6.5 (gloves+axe, survivor).
- Critic, worst first: dust like dimpled wet sand (n1, 02); sleeve a swollen smooth tube (06); laths flat, rim a thin outline (n3, 02, 07); small flame tuft detached at the right (n1); trousers without knee or ankle folds, stiff blanket (08); torn door edges thin and dark, no pale fibres (06).
- Tests: bot win 38.1 s, 1 flare taken, gap 220 cm; fail and restart pass. Frame 1080p median 11.0-13.0 ms, worst p95 15.1, max 17.0 (over the 16.7 ms budget for one frame in the apartment).

## Stage 6, S45 - broken plaster and grit instead of dust mounds (r57): WON, kept
- Changed: powder is thin and flat, 420 sharp plaster chips in a natural size mix lie on and round it (prop_debris.py drift(), shard()). Still 34,000 tris.
- Critic 85% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7 (r56b: 6.5), apartment+props 7 (r56b: 6.5), gloves+axe 6.5, thermal 7, survivor 6, motion 6.5. Round score 6 (survivor).
- Critic, worst first: broken door like cut-out sheet, few pale fibres (06); flames hard-edged, tuft floating at the right (n1); laths flat (n3, 02, 07); trousers smooth tubes, blanket stiff with a too large weave (08); sleeve swollen (06); chips without a powder layer or smears round them (n1, 02).
- Tests: bot win 37.5 s, 0 flares, gap 219 cm; fail and restart pass. Frame 1080p median 10.5-11.9 ms, worst p95 13.5, max 14.0.

## Stage 6, S46 - slimmer, darker coat arm with a clean reflective band (r58b): narrow win, kept
- Changed: forearm about 15% slimmer, folds calm down under the reflective band, sooty canvas with large stains, leather patch moved to the underside where it no longer faces the camera (prop_glove.py). First pass r58 had a pale, empty upper arm; never judged.
- Critic only 55% sure, close to a coin toss. Scores: fire+smoke 7, light 7.5, hallway+door 7.5, apartment+props 7, gloves+axe 7 (r57: 6.5), thermal 7.5, survivor 6.5, motion 7. Round score 6.5 (survivor).
- Critic, worst first: small flame tufts with no fuel under them (n1); laths flat, rim thin (n3, 02, 07); trousers smooth tubes, blanket a stiff shell with too large ribs (08); upper sleeve still without visible seams (06); torn door edges thin and dark (06); chips without powder or smears (n1, 02).
- Tests: bot win 37.0 s, 0 flares, gap 235 cm; fail and restart pass. Frame 1080p median 10.0-11.7 ms, worst p95 13.3, max 14.1.

## Stage 6, S47 - trousers with sharp folds at ankle and knee (r59b): LOST, undone
- Changed: deeper, sharper folds in the mesh, dark shading painted into the valleys (prop_human.py folds(), trouser_maps()). First pass r59 had hardly visible folds and hid the laces; never judged.
- Critic 60% sure for the old version: the new shin looks like shiny padded leather with rings, the old one reads as corduroy. Survivor 6 against 6.5, all else equal. Old build restored from human_r56. Script kept in tools/blender/unused, build in human_r59b_lost.
- Tests on it before the undo: bot win 37.0 s; fail and restart pass; survivor seen rising, following and in thermal (r59b_survivor).

## Stage 6, S48 - raw wood core under the torn door skin (r60): WON, kept
- Changed: under the top rail the painted front skin tears off 2-5 cm higher than the core, so a band of raw, fibrous wood shows; the core ends in uneven fibres (prop_door.py railbrk()).
- Critic 60% sure. Scores: fire+smoke 7, light 7.5, hallway+door 7.5 (r58b: 7), apartment+props 7, gloves+axe 7, thermal 7.5, survivor 6.5, motion 7. Round score 6.5 (survivor).
- Critic, worst first: blanket stiff, trousers smooth tubes (08); laths flat, rim a thin outline (n3, 02, 07); door panels still read thin, raw wood scarce, flying chips alike (06); rubble without powder or scuffs (n1, 02); small flame tufts without fuel (n1); sleeve without visible seams, band too clean (06).
- Tests: bot win 37.6 s, 0 flares, gap 208 cm; fail and restart pass. Frame 1080p median 11.2-11.6 ms, worst p95 14.6, max 16.5; GPU median 8.3-10.5.

## Stage 6, S49 - re-made blanket, relaxed hood and new face cloth together (r62): LOST, undone
- Changed: finer weave, hood smoothed into a round shape, broad hanging folds, new face cloth that clings to nose and cheeks with its own pale towel texture (tools/blender/unused/prop_human_s49_lost.py). Before that r61 (new cloth simulation, bending .25) and two more simulations were rejected by eye: rags, or a bare back while walking.
- Critic 75% sure for the old version: survivor 5.5 against 6.5, all else equal. "Faceted hood, pale patterned mask that reads like a broken face"; the old hood "drapes in folds".
- Tests on it: bot win 37.0 s, 1 flare taken, gap 228 cm; fail and restart pass. Frame 1080p median 11.5-13.4 ms, worst p95 15.8, max 17.9 (door break). Backup s6-r62 = this LOST version, do not restore it.

## Stage 6, S50 - plaid with a real weave, softer hanging folds (r63): WON, kept
- Changed on the r60 survivor: single irregular threads instead of 1.7 cm wide ribs in colour and normal map, almost no twill, blanket 8.5 mm instead of 11 mm thick, uneven folds hanging from the shoulders (prop_human.py yarn(), hangf). Hood and face cloth as before.
- Critic 80% sure. Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 7, thermal 7, survivor 6.5 (r60: 5.5), motion 6.5. Round score 6.5 (fire+smoke, survivor, motion).
- Critic, worst first: broken door like torn thin sheet, chips alike (06); lap panel a stiff flap with a straight hem, trouser leg a ribbed tube, hood outline faceted (08); flame tufts over pale floor without fuel (n1); laths flat (n3, 02, 07); sleeve smooth, band clean (06); walking frames very level, dark areas without sensor noise (m1-m6).
- Tests: bot win 38.1 s, 1 flare taken, gap 230 cm; fail and restart pass. Frame 1080p median 11.1-12.1 ms, worst p95 14.4, max 15.6.

## Stage 6, S51 - loose folds in the trouser leg (r65): coin toss, kept
- Changed: broad slanting folds in the leg mesh over the shin, irregular creases in the normal map, nothing painted, corduroy kept (prop_human.py SHIN, wr). r64 (normal map only) could hardly be seen; never judged.
- Critic only 53% for the new version ("by a hair"). Scores: fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 6.5, gloves+axe 7, thermal 7, survivor 6 (r63: 6), motion 6. Round score 6 (survivor, motion).
- Critic, worst first: door tears into thin shreds without core, chips uniform (06); lap panel stiff with a ruler-straight hem, hood outline polygonal, leg still a tube (08); flame tufts over a clean floor (n1); laths flat, plaster edge thin (n3, 02, 07); horizon almost level while walking, no sensor noise in the blacks (m1-m6); one orange tint over everything (02, n3).
- Tests: bot win 37.6 s, 1 flare taken, gap 217 cm; fail and restart pass. Frame 1080p median 10.7-12.5 ms, worst p95 14.1, max 20.0 (one game-thread frame in the last view, over the 16.7 ms budget; GPU 10.2).

## Stage 6, S52 - rounder hood outline, rolled hem (r66): LOST 47:53, undone
- Changed: finer mesh on the outside of the hood, hem that rolls and waves (tools/blender/unused/prop_human_s52_lost.py). 81,109 tris, just over the 80k limit.
- The critic saw no difference on the survivor and chose on the door break, which is random. No clear gain, so the rule applies: undone. The hood outline is visibly rounder in the thermal close-up (r66_survivor view 8 against r63_survivor), a view the critic does not get.
- Scores for the old version (r65): fire+smoke 6.5, light 7.5, hallway+door 7, apartment+props 7, gloves+axe 7, thermal 7.5, survivor 6, motion 6. Round score 6 (survivor, motion).
- Tests on r66: bot win 37.6 s, 0 flares, gap 214 cm; fail and restart pass. Frame 1080p median 10.9-12.2 ms, worst p95 15.5, max 16.7. Backup s6-r66 = this LOST version.

## Reading the scores
- Each round has a new critic, so scores drift between rounds by up to 1.5 for identical assets (survivor r31: 6.5, then 5, then 4.5 without any change). Trust the A/B inside a round, not the trend across rounds.

## Settings already proven (do not change again)
- LK_EntranceFill 0.8 cd (5.0 too bright). HandsFill 0.5 cd (1.1 too bright).
- LK_ClosetRim 0.22 cd (1.1 washed out the closet wall). LK_ClosetBounce 0.20 cd.
- Blanket must be baked laid flat, with the inner layer's UVs parked, or the bake is ruined.
- M_FR_Prop needs used_with_morph_targets.
- Shadow rays per local light 16, samples 8. Fire light (255,163,88), white balance 5600.
- ThermalZoom 1.75. Axe red (.046,.0085,.0065). Sofa cushions grow .028, bend .9.
- Play window must be 1920x1080 (fr_90 checks it; a PC restart reset it to 1280x720). Glove tint (.34,.40,.50); (.80,.78,.76) looks like skin.
- Inner door paint: chips few and only near edges; an even spread of chips looks like leopard spots.
- Glove: two-tone, base leather (.066,.031,.0115); lighter leather looks like bare skin in the helmet lamp. Axe bevel metallic about .58; higher goes black, there is little to reflect.
- MI_FR_Char (walls, trims) must stay Kind 3; only MI_FR_Timber glows (Kind 6).
- M_FR_Surface floor noise must be offset per tile (19 cm repeat = "floral stamp").
- Blanket: normal map made in prop_human.py textures(), never the old Survivor_N (aliased).
- Wall relief: keep prop_wall.py nearly flat (1 cm grid = puffy blisters); paint damage belongs in the material, clustered by a zone noise at P/1250.
- Trousers tint (.50,.45,.38); (1,.97,.92) makes the lit shin look like a bandage. Hood lighter than the shoulders, sewn binding on the edge.
- Survivor's fists at x .288/.292 (chest space): further in, the hands vanish inside the blanket.
- Axe: pitting as colour, hardly any height. Glove: black suede on heel, wrist and thumb saddle.
- Sofa cushions: pressure 1.15, sag .06-.078 (2.2 and .03 look plump).
- Small flame cards must start at the floor (z about -2); raised ones float as cut-off triangles. Flame streak noise close to square (1.7 x 1.25), stretched it looks like a curtain.
- Behind a hole use M_FR_Void; any lit dark material still reads as a stone slab through the smoke.
- Trousers tint is now (.42,.37,.31) with the corduroy map; (.62,.52,.41) makes the shin too pale again.
- Door: no falling board may keep the door's own top edge (prop_door.py, RAIL).
- Flame cards must cover what is behind them (Op from pow(I,.6)); with low opacity twelve cards add up to a pale sheet.
- Shoes: leather tint factor (.30,.285,.27) in shoe_maps(); without it the shoe looks like a bare foot.
- Sleeve: no leather patch on the side facing the camera, sooty canvas (.050,.038,.024); paler canvas looks inflated.
- Trousers: painting dark valleys and sharp rings makes them look like shiny padding (S47 lost); keep the corduroy.
- Blanket simulation: body pins stay at the old places (B_ in prop_human.py) and bending stiffness must not go down to .25 together with loose shoulder pins: the blanket bunches into rags and leaves the lap (r61, never judged). Slack belongs in the hood only.
- Face cloth: a pale or blotchy cloth reads as a broken face in the helmet lamp (S49); keep it dark and plain. If it is made to cling to nose and cheeks, the cling must end before the ears.
- Blanket weave: single irregular threads (yarn() in prop_human.py); the old 1.7 cm noise ribs looked like stripes stretched over the hood. Keep the r60 cloth simulation (sim_94_65.npy).
- Small changes to the survivor no longer show in view 08 (S51 53%, S52 47%): the next try must change the pose or the way the lap panel hangs, or be left alone.
- Floor powder flat, lump height .0028; .010 at that spacing looks like wet sand.


## Stage 6 frozen at round score 6 (user decision). Best: s6-r65c.

## Stage 7 — sound (no critic scoring)
Placeholder sounds replaced by CC0 recordings, 21 sounds added, backup s7-a. Peak -7.1 dBFS, no clipping; win, fail, restart pass; frame median 11.1-12.5 ms. Not yet judged by ear.
Levels proven not to clip together: Rumble .29, Breath .23, Knock .44, AxeHit .60-.62, DoorBreak .64, Flare .55, FlareWarn .42 (peaks in build_sounds.py).

## Loop B — integration round (2026-12-26), whole run instead of stills
Critic (fresh, judged the run before the fixes): fire + smoke 6.5, light 7, hallway + door 6.5, apartment + props 6, gloves + axe 5, thermal 6, survivor 4.5, motion 6 (stills only), flow 5.5. **Round score 4.5.** Photo at a glance: no.
Lower than stage 6 (6 to 6.5) with unchanged looks: this critic saw the whole run, including the escort close ups and the exterior, which the 8 views never show. No A/B this round.
Fixed: warning before the door-break flare 0.8 to 2.2 s, no overlapping warnings at the break, crouch hint for any real fire, no flares after the end, hint flicker, knocking after being found, ending with the survivor in the picture. Kept (tests pass, backup loopb-a). Not re-scored.
Proven: BreakFlareWarn 2.2, HintDelay .35, WarnHintRange 480, EndingTurnDelay .35.

## After the freeze — the bed round (bed1, 2026-12-27): WON, kept

- User feedback: the bed looked fake. Rebuilt whole: bent-tube steel frame with rails, brackets, bolts, spring strips, rubber feet and chipped enamel; a ticking mattress with about 6 cm sag; loose sheet, striped pillow and wool blanket, each a cloth simulation lying on the one below; the foot corner burnt. 29,257 triangles, 2K textures.
- Judged from four new fixed bedroom views on top of the usual eight (the burning furniture in view 07 is the sofa, not the bed).
- Fresh critic, blind A/B: 93% sure for the new version. Bed 7 (old 4). Round score 6 (motion).
- Critic, worst first: the burn at the foot is a thin glowing line, char fades like an airbrush; hard dark patches on the sheet read as holes; pillow plump with no head dent; blanket folds thick and rubbery.
- Tests: bot win 39.4 s, 0 flares; fail and restart pass. Frame median 10.0–10.8 ms.

## After the freeze — the sofa rounds (2026-12-27): sofa4 kept

| Round | Against | Sofa new / old | Result | Change |
|---|---|---|---|---|
| sofa1 | old sofa | 5.5 / 6.5 | lost (62%) | full rebuild; cushions flat like boards |
| sofa2 | old sofa | 6.5 / 5.5 | won (62%) | stuffed cushions, small creases, dirtier cloth |
| sofa3 | sofa2 | 5.5 / 6.5 | lost (62%) | good black char, bad faded stripes and edge |
| sofa4 | sofa2 | 6.5 / 6 | won (60%), kept | cloth of sofa2 + char of sofa3 + solid foam lump |

- sofa4: 30,347 triangles, one 2K set. Round score 5.5 (motion) — fire+smoke 6.5, light 7.5, hallway+door 7.5, apartment+props 6.5, gloves+axe 7.5, thermal 7, survivor 6.5, sofa 6.5.
- Left, worst first: the burnt seat is a thin hard crust with punched holes like cement; char stops at the cushion seam; the base and feet get lost in black; the stripes are too regular.
- All margins were narrow (60–62%) — the new sofa is not a clear win.
- Tests: bot win 40.4 s, 0 flares; fail and restart pass. Frame median 9.5–10.7 ms.
