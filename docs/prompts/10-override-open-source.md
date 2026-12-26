# 10-override-open-source — prompt version

> Override: project will be released as open source (MIT code, CC BY 4.0 assets, no Fab/Megascans/Meshy, no dependency on template/Starter Content/mannequin, Git LFS, LICENSE/CREDITS files).
>
> Source: claude.ai conversation "AAA shooter game ideas", message 49.

```text
OVERRIDE: OPEN-SOURCE RELEASE (wins over anything above)

- This project will be published in a public GitHub repo. Everything in it must be legal to redistribute as source files.
- Allowed: assets made in this project, plus CC0 or CC BY 4.0 sound recordings. Nothing from Fab, Megascans or Meshy. No NC, ND, SA, GPL, LGPL, "personal use" or unclear licences. If unsure, don't use it and ask me.
- Final content must not depend on Epic template, Starter Content or mannequin assets. You may use them as temporary stand-ins, but list each one in REPLACE.md. Make our own character Blueprint, input assets, simple survivor skeleton and animations. Standard engine features and plugins are fine.
- Never commit engine source code, API keys, personal paths or my private details.
- Commit the Blender scripts and source files.
- Set up a .gitignore for Unreal (Binaries, Intermediate, Saved, DerivedDataCache) and Git LFS for .uasset, .umap, .blend, textures and audio.
- Create README.md (UE version, setup, controls), LICENSE (MIT for code and Blueprints), LICENSE-ASSETS (CC BY 4.0) and CREDITS.md (source, author, link and licence for each third-party file).
- Before release, use the Reference Viewer or asset registry to check that nothing in /Game/FireRescue depends on template or third-party content. Then test a fresh clone. Do not publish or push. I will do that.
```
