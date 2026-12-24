# Better picture and exact frames (read online and in the game's own code, 2026-12-23)

Marks: **[26.4.1]** = confirmed for 26.4.1 (Modrinth's lists, or method names and calls read from the 26.4.1 jar on this PC). **[older/other]** = confirmed for another version or in a mod's source. **[guess]** = my guess. Nothing here was run.

## 1. Shaders
1. Use these [26.4.1]:
   - Sodium `mc26.4-0.9.4-fabric` (id `Q5eO2uNw`; lists 26.4 and 26.4.1)
   - Iris `1.12.5+26.4.1-fabric` (id `nBF8yX1c`; asks for exactly that Sodium)
2. The game here runs on **Vulkan** (its log says so) [26.4.1]. Iris 1.12.3 and later runs shaders on Vulkan (its changelog; its 26.4 code has a Vulkan side). Web pages saying "Iris is OpenGL only" are out of date. If a pack breaks, try `preferredGraphicsBackend:"opengl"` in `run/options.txt` [guess].
3. Add to the run. Simplest: put both jars in `mod/run/mods/` [guess: should load, as the game is no longer obfuscated]. Or in `build.gradle` [guess for this Loom; repository block from Modrinth]:
```
repositories { exclusiveContent {
  forRepository { maven { name = "Modrinth"; url = "https://api.modrinth.com/maven" } }
  filter { includeGroup "maven.modrinth" } } }
dependencies {
  runtimeOnly "maven.modrinth:sodium:Q5eO2uNw"
  runtimeOnly "maven.modrinth:iris:nBF8yX1c" }
```
   With Loom id `net.fabricmc.fabric-loom` (no remapping, as this project uses) it is `runtimeOnly`, not `modRuntimeOnly` [guess; the project's own `implementation` lines fit it]. Iris carries small libraries inside its jar; if the Gradle way fails on a missing class, use `run/mods`.
4. Free packs that list 26.4.1 [26.4.1]:
   - Complementary Reimagined `r5.10.1` (`ComplementaryReimagined_r5.10.1.zip`): keeps the Minecraft look. Try first [guess].
   - Complementary Unbound `r5.10.1`: more realistic.
   - BSL `10.1.10` (`BSL_v10.1.10.zip`): bright and soft.
   - Solas `3.10`. (MakeUp UltraFast and Photon list only up to 26.3.)
5. Put the zip, not unpacked, in `mod/run/shaderpacks/` [older/other: Iris 26.4 source].
6. Switch on without clicking: write `mod/run/config/iris.properties` before start [older/other: Iris 26.4 source]:
```
shaderPack=ComplementaryReimagined_r5.10.1.zip
enableShaders=true
disableUpdateMessage=true
maxShadowRenderDistance=32
```
7. Pack settings (bloom, motion blur, depth of field) go in `run/shaderpacks/<zip name>.txt`, one `NAME=value` a line [older/other: Iris source; the option names are inside each pack]. For exact frames turn motion blur off [guess].

## 2. Exact frames

### What the game does [26.4.1]
- Each drawn frame, `Minecraft.runTick` asks `DeltaTracker$Timer.advanceGameTime(real milliseconds)` how many ticks passed, runs them (at most 10), then `renderFrame`. Between ticks, things are drawn part-way ("partial tick"), from the real clock.
- So today's picture of a moving thing falls at a random moment between two ticks: it can jitter [guess from the code].
- The mod takes its picture at the end of a tick, before that tick's frame is drawn, so it saves the previous frame. This is why `settle` needs 2 [guess from the call order].

### Vanilla commands
| Command | Effect |
|---|---|
| `tick freeze` | Entities (not players or their mounts), block updates on time, fluids stop [older/other: wiki]. In the client, particles, `animateTick` (torch smoke etc.) and animated textures (water, lava, fire) stop too [26.4.1]. The camera can still move. Partial tick is held at 1 [26.4.1]. |
| `tick step 1` | One tick of all of that, then frozen again. |
| `tick rate N` | Below 20: everything is slow motion, client too. Above 20: the server speeds up, the client does not (`getTickTargetMillis` takes the longer of 50 ms and the server's) [26.4.1]. |
| `tick sprint N` | Server runs as fast as it can; the client does not keep up [guess from the same code]. Good for growing or filling a scene, not for filming. |

### Way A, no mixin: 20 pictures a second
1. `tick freeze`. Set up the scene, unfreeze briefly if new things must appear.
2. For each picture: set camera, `tick step 1`, wait 3 to 4 client ticks, take the picture.
3. Make the clip at 20 fps (or double frames / let ffmpeg blend to 30, which looks worse).
Movement, particles and textures then advance one tick per picture [guess: test with a falling block and a water block; server and client may be a tick apart].

### Way B, mixin: any rate (30, 60)
How recorders do it [older/other: source]:
- **Flashback** (`ExportJob`): freezes and steps its server; for each video frame runs as many client ticks as are due (`getAtlasManager().tick()` then `minecraft.tick()`), writes `timer.deltaTicks` and `timer.deltaTickResidual` itself, then `gameRenderer.update(timer)`, `gameRenderer.extract(timer, true)`, and renders. It also seeds the random numbers (also for particles) and waits for chunks.
- **ReplayMod** (`VideoRenderer`, `TimerAccessor`): replaces the timer, sets the tick length, and calls `tick()` itself for each elapsed tick.
- Flashback releases exist for 26.3 and 26.4, ReplayMod for 26.3; neither lists 26.4.1. Both film recorded replays, so they do not fit this tool. Minema is not on Modrinth.

Steps for our mod [guess]:
1. Mixin on `DeltaTracker$Timer.advanceGameTime(long)`: while filming, replace the time argument with a made-up clock. Add 1000/30 ms only when a new picture is wanted (33, 33, 34).
2. The integrated server has its own clock: keep `tick freeze` and send `tick step 1` each time the made-up clock passes a 50 ms line. Wait until it has arrived before drawing.
3. During a frozen wait the partial tick is forced to 1; set it through the timer as Flashback does, or keep `updateFrozenState(false)`.
4. Take the picture after `renderFrame`, not at tick end. Count waits in frames, not ticks.
5. With shaders: waves, leaves and shader clouds follow Iris's own real clock (`SystemTimeUniforms.Timer.beginFrame(nanoseconds)`) [older/other: source]. Mixin that argument too, or they race. Each extra draw of the same moment must not advance it. Shaders that blend frames need a few draws after a camera cut [guess].

## 3. Pictures bigger than the window
The game's panorama code (`Minecraft.grabPanoramixScreenshot`) does exactly this [26.4.1]:
`window.setWidth/Height` -> `mainRenderTarget.resize(w,h)` -> `gameRenderer.update(DeltaTracker.ONE)` -> `extract(...)` -> `renderLevel()` -> `Screenshot.grab(...)` -> put the old size back.

Steps [guess]:
1. At job start: `mc.getWindow().setWidth(2160); setHeight(3840); mc.gameRenderer.resize(2160,3840);` (all three are public [26.4.1]). `resize` also resizes the world renderer's targets.
2. Keep it for the whole job and let the normal loop draw. A real window resize will undo it. The window itself may look wrong.
3. Save with `Screenshot.takeScreenshot(target, 2, consumer)`: the number is a downscale factor [26.4.1], giving 1080x1920 with smooth edges. The size must divide by it.
4. `mc_film.video` must then expect the new size.
This also gets round a window that cannot be taller than the screen (today's `setWindowed`).

## 4. A camera that is not a player
What exists [26.4.1]: `Minecraft.setCameraEntity(Entity)` sets `Camera.setEntity`. `Camera.alignWithEntity` places the view from that entity's old and new position, eye height and view angles. `Camera.setPosition` and `setRotation` are protected. `Camera.calculateFov` uses the whole-number option `options.fov`.

Way 1, no mixin [guess]:
1. Make a client-only marker or armor stand (not added to the server).
2. Each picture: `cam.snapTo(x,y,z,yaw,pitch); cam.setOldPosAndRot();` then `mc.setCameraEntity(cam)`. A marker has no eye height, so no offset.
3. Keep the spectator player near, or far chunks will not load.

Way 2, mixin (how free cameras can force a view) [guess]: inject at the end of `Camera.alignWithEntity` and call `setPosition` and `setRotation`. Inject into `calculateFov` to return a decimal number, for a smooth zoom (today's whole-number `fov` steps visibly on slow zooms [guess]).

## Order I would try [guess]
1. Way A test (no code change). 2. Sodium + Iris + Complementary. 3. Picture after the frame, made-up clock. 4. Double size with downscale 2.

## Sources
- https://api.modrinth.com/v2/project/iris/version
- https://api.modrinth.com/v2/project/sodium/version
- same path for complementary-reimagined, complementary-unbound, bsl-shaders, solas-shader, makeup-ultra-fast-shaders, photon-shader, flashback, replaymod
- https://support.modrinth.com/en/articles/8801191-modrinth-maven
- https://github.com/IrisShaders/Iris/tree/26.4 (IrisConfig.java, Iris.java, SystemTimeUniforms.java, MixinVulkanBackend.java)
- https://github.com/Moulberry/Flashback (exporting/ExportJob.java)
- https://github.com/ReplayMod/ReplayMod (VideoRenderer.java, TimerAccessor.java)
- https://minecraft.wiki/w/Commands/tick
- Local: the 26.4.1 jar in `C:\Users\Quan\mc-film\mod\.gradle\loom-cache`; `run\logs\latest.log`; `build.gradle`
