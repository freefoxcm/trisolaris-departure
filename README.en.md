# Departure of the Trisolaran Fleet

[简体中文](README.md) · **English**　｜　[Explore all 27 ships ↗](https://freefoxcm.github.io/trisolaris-departure/?lang=en)

![00:27 · Three suns above the homeworld as ships return to formation](docs/cover.png)

> Three suns. More than two hundred civilizations. In our world, no one dares promise a child that the sun will rise tomorrow.

The camera starts beside a single running light on the mothership. It slips past ships returning to formation and pulls back until the whole fleet comes into view. At 120.24 seconds, the narrator delivers the last words, “There is no way back.” The first engines fire. The camera races through the formation and turns for one last look at home.

Mr.Lu directed and produced this unofficial fan film inspired by *The Three-Body Problem*. This repository brings together the **B52 Blender fleet, the continuous camera move and Rocket B sound mix from B55, and the third cut of the end credits**. The finished film runs for 200 seconds at 2580 × 1080 and 60 fps. Its 12,000 frames cover a three-minute voyage and a 20-second credit sequence featuring ten ships.

**[Download the Blender fleet](https://github.com/freefoxcm/trisolaris-departure/releases/download/v1.0.0/Keel-R11-B52.blend)** · [Render proxies](https://github.com/freefoxcm/trisolaris-departure/releases/download/v1.0.0/proxies.zip) · [Build from scratch](modeling/INDEX.md) · [Recording script in Chinese](voice/README.md) · [Build guide in Chinese](docs/build.md) · [Asset terms](ASSETS.md)

Open `Keel-R11-B52.blend` in Blender 5.2.3 to inspect the models and a 43-second demonstration of their moving parts. Jump to frame 2496 to watch the hatch lock. Python drives the fleet and camera in the three-minute film. The finished video contains third-party audio and is omitted from the release.

## Ship evolution gallery

[Browse all 27 ships online](https://freefoxcm.github.io/trisolaris-departure/?lang=en) · [Orbit Tianquan in 3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=01&view=3d) · [HTML source](docs/index.html)

Choose a hull number or filter by ship type. Switch between R8, B48 and B52, put the three renders side by side, or drag the divider to inspect a detail. For offline viewing, download the repository and open `docs/index.html` in a browser.

All 81 full-ship views were rendered from the three Blender scenes using [archive mode](credits/portraits.py). The 27 close-up pairs show changes made between B48 and B52. Two pairs compare sister ships in B52 at different points in a work shift. Compare gate three on [24 and 26](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=24&view=detail) or hatch C08 on [25 and 27](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=25&view=detail). Use ← and → to change ships and 1, 2 or 3 to select a revision.

### Explore the models in 3D

Select **3D** to load the current ship. Drag to orbit, scroll to zoom toward the pointer and right-drag to pan. Use **Reset** to return to the starting view. On a touchscreen, drag with one finger, or pinch and pan with two. With the canvas focused, use the arrow keys, +, − and 0.

Each of the 27 ships has its own [web mesh](credits/web_models.py) exported from frame 2110 of the B52 scene. A recent browser with WebGL 2 and gzip decompression support can open the gallery online or offline. The web models simplify small geometry, materials and lighting. Open the Blender project for animated mechanisms and full shading. R8 and B48 are available as still renders.

### The ten ships in the credits

The rows follow the order of the final credits. **Read across a row to follow one hull.** We rendered R8 and B48 from saved Blender scenes using the camera angles from the credits. The B52 column shows the original plates before lettering. Click a ship name to open its gallery entry, or an image to see it at full resolution. Each ship fills its own frame, so the pictures cannot establish relative length. Lighting, sample counts and materials also affect the comparison.

| Ship and first appearance in the credits | R8 · Fleet assembly | B48 · Decks and lighting | B52 · Final plate |
|:--|:--:|:--:|:--:|
| [**20 Tianshu · 天枢**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=20) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=20&view=3d)<br>Planetary Orbital Cannon<br>03:00.000 | [![20 Tianshu · 天枢 R8](docs/R8/20.png)](docs/R8/20.png) | [![20 Tianshu · 天枢 B48](docs/B48/20.png)](docs/B48/20.png) | [![20 Tianshu · 天枢 B52](credits/plates/20.png)](credits/plates/20.png) |
| [**06 Yingxie · 影楔**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=06) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=06&view=3d)<br>Scout<br>03:02.150 | [![06 Yingxie · 影楔 R8](docs/R8/06.png)](docs/R8/06.png) | [![06 Yingxie · 影楔 B48](docs/B48/06.png)](docs/B48/06.png) | [![06 Yingxie · 影楔 B52](credits/plates/06.png)](credits/plates/06.png) |
| [**14 Chiyao · 赤鳐**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=14) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=14&view=3d)<br>Escort<br>03:04.283 | [![14 Chiyao · 赤鳐 R8](docs/R8/14.png)](docs/R8/14.png) | [![14 Chiyao · 赤鳐 B48](docs/B48/14.png)](docs/B48/14.png) | [![14 Chiyao · 赤鳐 B52](credits/plates/14.png)](credits/plates/14.png) |
| [**10 Xirang · 息壤**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=10) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=10&view=3d)<br>Supply Ship<br>03:05.717 | [![10 Xirang · 息壤 R8](docs/R8/10.png)](docs/R8/10.png) | [![10 Xirang · 息壤 B48](docs/B48/10.png)](docs/B48/10.png) | [![10 Xirang · 息壤 B52](credits/plates/10.png)](credits/plates/10.png) |
| [**27 Bailu · 白鹭**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=27) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=27&view=3d)<br>Communications Ship<br>03:07.867 | [![27 Bailu · 白鹭 R8](docs/R8/27.png)](docs/R8/27.png) | [![27 Bailu · 白鹭 B48](docs/B48/27.png)](docs/B48/27.png) | [![27 Bailu · 白鹭 B52](credits/plates/27.png)](credits/plates/27.png) |
| [**22 Xingji · 星戟**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=22) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=22&view=3d)<br>Attack Ship<br>03:09.300 | [![22 Xingji · 星戟 R8](docs/R8/22.png)](docs/R8/22.png) | [![22 Xingji · 星戟 B48](docs/B48/22.png)](docs/B48/22.png) | [![22 Xingji · 星戟 B52](credits/plates/22.png)](credits/plates/22.png) |
| [**15 Kaiyang · 开阳**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=15) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=15&view=3d)<br>Attack Ship<br>03:11.433 | [![15 Kaiyang · 开阳 R8](docs/R8/15.png)](docs/R8/15.png) | [![15 Kaiyang · 开阳 B48](docs/B48/15.png)](docs/B48/15.png) | [![15 Kaiyang · 开阳 B52](credits/plates/15.png)](credits/plates/15.png) |
| [**08 Jinji · 烬脊**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=08) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=08&view=3d)<br>Attack Ship<br>03:13.583 | [![08 Jinji · 烬脊 R8](docs/R8/08.png)](docs/R8/08.png) | [![08 Jinji · 烬脊 B48](docs/B48/08.png)](docs/B48/08.png) | [![08 Jinji · 烬脊 B52](credits/plates/08.png)](credits/plates/08.png) |
| [**24 Tianxuan · 天璇**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=24) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=24&view=3d)<br>Battleship<br>03:15.017 | [![24 Tianxuan · 天璇 R8](docs/R8/24.png)](docs/R8/24.png) | [![24 Tianxuan · 天璇 B48](docs/B48/24.png)](docs/B48/24.png) | [![24 Tianxuan · 天璇 B52](credits/plates/24.png)](credits/plates/24.png) |
| [**01 Tianquan · 天权**](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=01) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=en&ship=01&view=3d)<br>Mothership<br>03:17.167 | [![01 Tianquan · 天权 R8](docs/R8/01.png)](docs/R8/01.png) | [![01 Tianquan · 天权 B48](docs/B48/01.png)](docs/B48/01.png) | [![01 Tianquan · 天权 B52](credits/plates/01.png)](credits/plates/01.png) |

The [ship register](fleet.json) supplies the credit labels. Each record gives the hull number, type, final Chinese name, English type, Blender object ID and start frame relative to the credits. The names above use Mandarin pinyin. **The supply ship in the final cut is No. 10, the twin-tank variant.** Only the ten featured ships have official names within this project. The gallery groups the other seventeen by design and hull number. For example, “Chiyao class” identifies a sister ship of No. 14. Only No. 14 bears the name Chiyao in the credits.

### Details to look for

| Ship | Design changes |
|---|---|
| 20 Tianshu | A large ring surrounds two long prongs. In B49, twin supports connect the light to its mounting plate. Dimming the light strip reveals the segments of the ring. |
| 06 Yingxie | The short wedge and curved red stripe survived every pass. B50 separated the flanges, liners and central divider of the twin nozzles and left the sensor bay open for calibration. B51 added a flyby. |
| 14 Chiyao | The red and white leading edge remained as the paint mottling faded. In B52, frames 2161–2340 show 18 louvers opening in two staggered rows. |
| 10 Xirang | B46 brought out the paired tanks, end flanges and exposed piping. B50 concentrated wear under the tank straps, on locking bars and around attachment points. |
| 27 Bailu | Twin masts and an open ring give the ship its vertical silhouette. B49 retracted the umbilical and added radiator fins to the main mast. In B52, hatch C08 slides shut, six clamps engage and the warning light goes out. |
| 22 Xingji | Look at the gaps between the three prongs. Reflections at the wing roots and along the belly help separate them in backlight. |
| 15 Kaiyang | A crossbeam joins two broad hulls. Later passes added wiring bays, clamps and evidence of repairs to the bridge between them. |
| 08 Jinji | The long wedge bow and orange shoulders carried through to the credits. Heat discolors the shoulder panels. In B52, frames 2041–2160 show four exhaust plumes building power in sequence. |
| 24 Tianxuan | A low bridge and long gold lines emphasize the ship’s length. R9 scaled it down by 30%, and the change to the mothership’s bow in R10 prompted a further reduction of about 6.8%. Its service bay remains in use. |
| 01 Tianquan | R10 replaced the pointed bow of R8 with two flat-ended deck extensions. B47–48 added curved aft decks on two levels with offset lighting cycles. In B52, the inspection probe folds around a support strut to return to its cradle. |

## Rebuild the fleet from an empty scene

[Step-by-step source index](modeling/INDEX.md) · [Builder](modeling/build.py) · [Dependency graph](modeling/plan.py) · [Scene checks](modeling/source/check_final.py)

The repository includes the scripts, design parameters and ship register needed for a clean build. **You can leave the release files, proxies and old Blender scenes out of the checkout.** Stop at `attack5` to experiment with hull shapes, or run `verify` to build and check all 27 ships with their final credit names. B52 is the final model revision. B55 renders the film.

### First run

Run these commands in Windows PowerShell at the repository root. We tested Python 3.12 and Blender 5.2.3 LTS. Adjust `BLENDER` to your installation. Blender includes `bpy`, `bmesh` and NumPy. Host Python uses the [pinned packages](requirements.txt) for mesh, texture and cross-section processing. B39 needs a graphics driver capable of creating a standalone OpenGL 3.3 context. The historical scripts retain CUDA / OptiX settings. We tested on NVIDIA hardware. Allow 15 GB of free space for the full build.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:BLENDER = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $py -X utf8 modeling/build.py --plan verify
& $py -X utf8 modeling/build.py attack5
& $py -X utf8 modeling/build.py --resume verify
```

1. `--plan verify` prints the order without running Blender. `attack5` builds six attack ships in three designs from scratch. Inspect `work/modeling/Triad-R5/Triad-R5.blend`. If you skip this trial, omit `--resume` from the last command.
2. `--resume verify` fills in the dependencies in the same workspace and writes `work/modeling/Keel-R11-B52.blend` and `rebuild-report.json`. Substitute `R3`, `R8`, `R11` or `B48` for `verify` to stop earlier. The index lists each output relative to the workspace.
3. If a step fails, check `work/modeling/.built/STEP.log`, fix the environment and retry with `--resume`. The builder copies sources into the workspace and starts a fresh process for each Blender step. Resume checks completion markers and outputs only. After changing code or parameters, use a new directory such as `--out work/test-02`.

### How the branches fit together

| Target | Inputs and order | What changes |
|---|---|---|
| R1 → R2 → R3 | Build `KE`, `JL` and `LF` from empty scenes → merge and localize → arrange with `positions-HM.json` → revise scouts | KE provides the base fleet and JL the escorts. Assembly reads LF under its historical alias LH. R3 revises 06 and 07 and leaves space for attack ships, retaining 17 hulls. |
| R4 / R5 → R6 | R3 + `attack4` → R4. **R3 + `attack5` → R5** → R6 | Each branch adds six attack ships. R4 preserves the earlier design. R5 starts directly from R3. R6 adds propulsion effects to the 23-ship scene. |
| 01 Tianquan | R3 → `mother` → `aft` → `open` → `cut` → `hangar` → `deck` → `wells` → `triple` → `keel` → `arc` | Move the superstructure aft, clear the foredeck, cut the hangar and three lift wells, then loft the bow. R7 uses the curved bow. `keel` and `arc` feed `flat` for R10. `dawn` rebuilds that version for R11. |
| 24 Tianxuan / 27 Bailu | `mother` → `vigil` → `pass11` → `pass18`. R3 → `relay` → localize → `relay4` → localize → `pulse` | Battleship passes 12–17 branch independently from Pass11. Communications hull 08 became 25 at assembly and gained sister ship 27 in R8. Relay08 has its own R4, separate from the attack fleet’s R4. |
| R7 → R8 → R9 → R10 | Scan `R6`, `arc`, `pass18` and `pulse` → `stage7` → R7 → measure → R8 → check → R9 → check and fit `flat` | R7 combines 25 hulls. R8 pairs 24 and 25 with 26 and 27. R9 checks the camera path and scales the battleships down by 30%. R10 installs the flat twin bow and reduces both battleships by another 6.8%. |
| R11 | R10 + `dawn` → `metric` → sample mounting surfaces and nozzle positions → run `polish1` through `polish5` in sequence → deliver | Unify units and the moving reference frame, then add deck equipment, lighting, exhaust, wear and cameras. R01–R05 files here are internal R11 steps. |
| B36–B39 → B46 | R11 → extract beacon mesh → B36 geometry → B37 normals. Bake with surface grain, B38 shaders and atlas → merge and refine B39 → `probe` → B46 | Pack six textures and keep a separate B39 mothership branch. Give 09, 10, 18 and 19 distinct cargo roles. No. 10 Xirang carries twin tanks. Standalone previews use a plain background so the old star image is optional. |
| B47 → B48 → B49 → B50 | Scan the B46 fleet and `solo39` → `ribs` → `solo47` → fit to B46 → upgrade in sequence | Build two curved aft decks from sampled profiles, recess light guides, correct mounts, rings and hatches, then detail nozzles, seams and wear per ship. |
| B51 → B52 → `final` → `verify` | B50 → thrust and cameras → mechanical animation → [apply credits](modeling/source/credit_names.py) → reopen and check | Fold the arm, lock the airlock and stagger the louvers. [fleet.json](fleet.json) names the ten featured hulls. The other ships retain their numbers. Early scripts keep historical names for object lookups. |

### Edit a cross-section

Start with `hulls` in the [attack ship layout](modeling/source/Triad-R5/layout.py). Each part, from the core to the shoulder armor and bridge, has a series of stations along the hull. Each row gives longitudinal position, half-width, crown, keel and an optional lateral offset in meters. Change `(-41,29,15,-17)` in the first `Core` to `(-41,31,15,-17)` to widen that section by four meters. Build a separate copy with `& $py -X utf8 modeling/build.py --out work/wider attack5`.

The [geometry tools](modeling/source/Triad-R5/forge.py) join sections, close the ends and bevel edges. The [plating](modeling/source/Triad-R5/plates.py) and [assembly](modeling/source/Triad-R5/yard.py) scripts fit panels, beams and equipment. [Surface](modeling/source/Triad-R5/surface.py) defines materials and [contact checks](modeling/source/Triad-R5/contact.py) help locate gaps and intersections. Inspect the shoulder-to-beam joint before merging your edit into R5. Pairs 08/17, 15/16 and 22/23 correspond to Jinji, Kaiyang and Xingji.

**Check the result.** `verify` reopens the file and checks for external libraries, six packed textures, a 2,580-frame timeline and an active camera at sampled frames. Our rebuild matched the [v1.0.0 reference](modeling/expected.json) for all 27 hulls by object ID, role, credit name, mesh count, vertices and faces, totaling 7,646,311 polygons. This check does not compare individual coordinates, rendered pixels or file hashes. Stop at `final` for a custom design.

## Building the fleet

### 1. Establish the silhouettes and check the scale

R7 brought together three attack ship designs, a battleship, a communications ship and the mothership. R8 placed No. 01 at the center with 13 pairs around it. Individual portraits helped us judge silhouettes. Formation shots revealed which ships blocked one another. When the new bow shortened the mothership in R10, we shortened both battleships to match. R11 switched to meters and put the camera and fleet in a shared moving frame of reference.

**The Blender scene contains 27 ships. A formation in the film has 25 positions.** The [formation table](Voyage180/tier25/flight.py) reuses several hulls. The motion scripts calculate 256 groups, giving the renderer up to 6,400 candidate instances to check against the camera’s field of view. No. 27 Bailu in the credits and its sister ship No. 25 in the formation are separate objects.

### 2. Build details that hold up in close-up

B39 restored the mothership’s materials and running lights. B46 gave each of the four supply ships a distinct cargo configuration. In B47–48, light guides followed the curve of the decks. B49–50 addressed floating mounts, intersecting pipes and repetitive wear patterns. B51 introduced thrust controls. By B52, the hatches, service arm and cooling louvers each had a timed sequence.

[Service arm](Mother01/B52/arm.py) · [Airlock](Mother01/B52/airlock.py) · [Cooling](Mother01/B52/thermal.py) · [Lighting and propulsion](Mother01/B52/systems.py)

### 3. Time the camera move to the narration

A [timing map](Voyage180/B41-voice/home-light/cueclock.py) converts film time to scene time. The [B42–44 flight paths](Voyage180/voyage44/rail.py) bring the ships into formation along separate lanes. Between 46 and 63 seconds, the three suns slip behind the planet as the narrator calls it “our last home.” After ignition, the camera accelerates, threads between the supply ships, skims the orbital cannon and overtakes the mothership.

![02:13 · Successive waves of ignition reveal the depth of the formation](docs/departure.png)

### 4. Render a continuous shot in resumable batches

The [layer generator](Voyage180/voyage55/layers.py) uses ModernGL for the star field, planetary occlusion and exhaust. It records camera transforms, ship positions and orientations. The [planner](Voyage180/voyage55/planner.py) chooses one of five levels of detail based on the largest projected size of each ship during that second. The [Cycles renderer](Voyage180/voyage55/render.py) uses full models nearby, proxies in the distance and AgX for the final view. It composites the background and exhaust with the fleet. B55 keeps one Blender process alive for three seconds of footage, reusing instances across consecutive seconds.

In a [360-frame benchmark](Voyage180/voyage55/B55-runs.csv), the six one-second samples took 520.07 seconds in B54 and 478.81 seconds in B55, a saving of about 7.93%. We ran this sample once, so it cannot predict the runtime for the whole film. B56 was a later experiment with the ring lights. The 200-second cut uses B55.

### 5. Let the last line set the ignition cue

The [six-part recording script](voice/README.md) includes performance directions. The [39-line cue sheet](voice/cues.csv) lists subtitle and recording windows separately. The first pass aligned individual characters. The second replaced the line beginning “Our only wish for this fleet.” The third tightened the pauses and recut the vow. The last subtitle disappears at 02:00.240. Rocket B brings in the ignition sound at that instant, then fades back into continuous thrust by 136 seconds.

[Fit recordings](voice/record.py) · [Pickup edits](voice/pickups.py) · [Engines and mix](voice/soundtrack.py) · [Rocket B](voice/rocket.py) · [Chinese subtitles](Voyage180/voyage55/B55.zh.srt) · [ASS styling](Voyage180/voyage55/B55.ass) · [Chapters](Voyage180/voyage55/chapters.txt)

![02:50 · Looking back at the homeworld from ahead of the fleet](docs/return.png)

### 6. Cut the portraits to the music

The picture fades from 178.25 seconds and holds black from 179.5 to 180 seconds. The credits grew from 15 to 20 seconds. The ten portraits follow a 24-beat sequence, with the last sustained note reserved for Tianquan and the special thanks. The [assembly script](credits/finish.py) keeps the first 10,679 frames of the feature and re-encodes 1,321 frames including the transition. The finished film has 22 chapters.

## Credits and third-party resources

> AI independently searched for all external resources and references. If any material infringes your rights, please let me know and I will remove it immediately.

Mr.Lu directed and produced the film. The credits list Astra 6.3 for planning, modeling, rendering, editing, sound, writing and concept art, with DeepSeek v4.1-Flash sharing the writing credit. Modeling and rendering used Blender 5.2.3. Special thanks to [**@阿刁不会飞**](https://github.com/Mr-Diaolvyu).

| Use | Resources in the original cut |
|---|---|
| Music | One-man-band rock arrangements of 《太空电梯》 and 《开启新征程》 by @万伟康music |
| Narration and effects | ElevenLabs, **Sage Soothing & Gentle** voice and a rocket ignition effect |
| Title | Source Han Sans SC (SourceHanSansSC-VF.ttf), yuweij (yuweij.ttf), Bebas Neue (BebasNeue-Regular.ttf) |
| Subtitles | Microsoft YaHei |
| Credits | Source Han Sans SC, Segoe UI and Bebas Neue. The public scripts can fall back to locally installed Microsoft YaHei and Arial. |

The repository and release exclude music, font files, voice packs, synthesized recordings, third-party sound effects, the original mix and the finished film. You can supply your own licensed local files as described in the [build guide](docs/build.md). Update the credits if you replace the narration or music.

## License

Code and shaders use the [MIT License](LICENSE). Original models, textures, renders and writing are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent the author holds the relevant rights. Credit **Mr.Lu (freefoxcm)**, link to this project and the license, and indicate changes. The [asset terms](ASSETS.md) exclude the original literary work, quotations and third-party resources.
