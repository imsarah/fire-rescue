# 06-blender-headless-addendum — prompt version

> Answer to 'does it use headless blender or anything?': headless Blender for props from stage 4, Blender MCP only live.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 39.

```text
BLENDER: Not needed for stages 1-3. In stage 4, make props with headless Blender: write a re-runnable Python script per prop and run it with `blender -b --factory-startup --python <script>`. Find the Blender path first and tell me if it isn't installed. Use real-world scale, applied transforms, clean UVs and sensible pivots (door pieces at their hinge or break point). Export to FBX or glTF, import into /Game/FireRescue/Props, then check scale, normals, materials and collision in Unreal. Render a small preview and look at it before importing. Don't run heavy Blender renders while Unreal is being tested. Use Blender MCP only when I ask to work on a piece live.
```
