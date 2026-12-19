# 建模脚本索引 · Modeling scripts

[中文建模教程](../README.md#从空场景重建舰队) · [English tutorial](../README.en.md#rebuild-the-fleet-from-an-empty-scene) · [build.py](build.py) · [plan.py](plan.py)

`python -X utf8 modeling/build.py --plan verify` 列出定稿路径。表中「打开」为 Blender 启动时加载的场景，「另需」为脚本还要读取的工作区产物。点击脚本查看源码。`@` 表示使用外部 Python。构建器会准备 KE、JL、LH 三个旧文件名，并把根目录的舰名表复制为 `credits.json`。输出列相对于 `work/modeling/`，部分本地化和单舰步骤会原地更新上一步的文件。

Run `python -X utf8 modeling/build.py --plan verify` for the final build order. **Open** identifies the scene loaded at startup. **Also needs** lists other prerequisites in the workspace. Each script links to its source. `@` selects host Python. The builder prepares the KE, JL and LH aliases and copies the ship register to `credits.json`. Outputs are relative to `work/modeling/`. Localization and some solo steps update the previous file in place.

## 分支合并图 · Branches and merges

```mermaid
flowchart TD
    A["KE + JL + LF"] --> B["R1 → R2 → R3"]
    B --> R4["R4 · Triad"]
    T4["attack4"] --> R4
    B --> R5["R5 → R6"]
    T5["attack5"] --> R5
    B --> M["mother"]
    M --> K["aft → hangar → triple → keel"]
    K --> ARC["arc"]
    M --> V["vigil → pass11 → pass18"]
    B --> P["relay → relay4 → pulse"]
    R5 --> R7["R7 · 25"]
    ARC --> R7
    V --> R7
    P --> R7
    R7 --> R8["R8 · 27 → R9"]
    ARC --> F["flat"]
    K --> F
    F --> R10
    R8 --> R10
    F --> D["dawn"]
    D --> R11
    R10 --> R11
    R11 --> S["B36 → B37 → B39-stage"]
    S --> BF["B39 → B46"]
    S --> BS["solo39"]
    BS --> BR["ribs → solo47"]
    BF --> BR
    BF --> B47
    BR --> B47
    B47 --> E["B48 → B49 → B50 → B51 → B52"]
    E --> Z["final → verify"]
```

## 读懂历史文件 · Reading the archive

- `keel*.py` 保存不同阶段的整舰生成器。`pass_*`、`passes_*`、`assemble_*`、`yard_*`、`studio_*` 和各目录中的 `rN` 保存修改、组装与检查过程。数字和字母代表不同试验，按文件名依次执行会重复改动。缩进的 `.inc` 片段由上层文件拼入。
- `keel*.py` captures successive generators. The pass, assembly, yard and studio scripts and `rN` folders preserve edits, assembly and inspection variants. Running the archive alphabetically can apply an edit twice. Indented `.inc` fragments belong inside their callers.
- 复现请使用本表链接的 `source/` 下的脚本。仓库根目录的 `Mother01/B52` 是早先公开的增量代码。旧预览和实验可能还要制作时的场景或缓存。校验覆盖通往 `verify` 的路径，历史试验未逐一复跑。
- Use the linked `source/` tree for rebuilding. The repository-level `Mother01/B52` contains the earlier incremental example. Some historical previews and experiments expect production caches or scenes. We tested the path to `verify`. We have not rerun every archived experiment.

## 定稿路径 · Final build

| 步骤 · Step | 打开 · Open | 另需 · Also needs | 脚本和参数 · Script and arguments | 主要输出 · Primary output |
|---|---|---|---|---|
| `KE` | — | — | [`keel_KE.py`](source/keel_KE.py) | `Keel-KE-rebuilt.blend` |
| `JL` | — | — | [`keel_JL.py`](source/keel_JL.py) | `Keel-JL-rebuilt.blend` |
| `LF` | — | — | [`keel_LF.py`](source/keel_LF.py) | `Keel-LF-rebuilt.blend` |
| `R1-merge` | KE | JL, LF | [`assemble_review_R1.py`](source/assemble_review_R1.py) | `Keel-R1.blend` |
| `R1` | R1-merge | — | [`local_review_R1.py`](source/local_review_R1.py) | `Keel-R1-Fleet.blend` |
| `R2` | R1 | — | [`render_R2_review.py`](source/render_R2_review.py) `model-only` | `Keel-R2.blend` |
| `R3` | R2 | — | [`build_R3.py`](source/build_R3.py) | `Keel-R3.blend` |
| `attack5` | — | — | [`Triad-R5/build.py`](source/Triad-R5/build.py) `8 release` | `Triad-R5/Triad-R5.blend` |
| `R5` | R3 | attack5 | [`Triad-R5/merge.py`](source/Triad-R5/merge.py) | `Triad-R5/Keel-R5.blend` |
| `R6` | R5 | — | [`Triad-R6/render.py`](source/Triad-R6/render.py) `8 save fleet dry` | `Triad-R6/Keel-R6.blend` |
| `scan-R6` | R6 | — | [`scan_R7.py`](source/scan_R7.py) | `R7-Keel-R6.json` |
| `mother` | R3 | — | [`Mother01/yard.py`](source/Mother01/yard.py) `8 save` | `Mother01/Mothership-01.blend` |
| `aft` | mother | — | [`Mother01/relocate.py`](source/Mother01/relocate.py) | `Mother01/Mothership-01-Aft.blend` |
| `open` | aft | — | [`Mother01/clear_forward.py`](source/Mother01/clear_forward.py) `build` | `Mother01/Mothership-01-OpenDeck.blend` |
| `cut` | open | — | [`Mother01/bay_cut.py`](source/Mother01/bay_cut.py) | `Mother01/cutaway.blend` |
| `hangar` | cut | — | [`Mother01/bay.py`](source/Mother01/bay.py) | `Mother01/Mothership-01-Hangar.blend` |
| `deck` | hangar | — | [`Mother01/layout.py`](source/Mother01/layout.py) | `Mother01/Mothership-01-Deck.blend` |
| `wells` | deck | — | [`Mother01/triple_cut.py`](source/Mother01/triple_cut.py) | `Mother01/three-wells.blend` |
| `triple` | wells | — | [`Mother01/triple.py`](source/Mother01/triple.py) | `Mother01/Mothership-01-Triple.blend` |
| `keel` | triple | — | [`Mother01/hammer_v2.py`](source/Mother01/hammer_v2.py) `audit save` | `Mother01/Mothership-01-Keel.blend` |
| `arc` | keel | — | [`Mother01/loft_refine.py`](source/Mother01/loft_refine.py) `10 save` | `Mother01/Mothership-01-Arc.blend` |
| `scan-arc` | arc | — | [`scan_R7.py`](source/scan_R7.py) | `R7-Mothership-01-Arc.json` |
| `vigil` | mother | — | [`Vigil09/source/make.py`](source/Vigil09/source/make.py) `4 save` | `Vigil09/Vigil-24.blend` |
| `pass11` | vigil | — | [`Vigil09/Pass11/src/make.py`](source/Vigil09/Pass11/src/make.py) `11 save` | `Vigil09/Pass11/Vigil-24-Pass11.blend` |
| `pass18` | pass11 | — | [`Vigil09/Pass18/src/make.py`](source/Vigil09/Pass18/src/make.py) | `Vigil09/Pass18/Vigil-24-Pass18.blend` |
| `scan-pass18` | pass18 | — | [`scan_R7.py`](source/scan_R7.py) | `R7-Vigil-24-Pass18.json` |
| `relay` | — | R3 | [`Relay08/make.py`](source/Relay08/make.py) `2 save` | `Relay08/Egret-08.blend` |
| `relay-local` | relay | — | [`Relay08/localize.py`](source/Relay08/localize.py) | `Relay08/Egret-08.blend` |
| `relay4` | R3 | relay-local | [`Relay08/join.py`](source/Relay08/join.py) | `Relay08/Keel-R4.blend` |
| `relay4-local` | relay4 | — | [`Relay08/localize.py`](source/Relay08/localize.py) | `Relay08/Keel-R4.blend` |
| `pulse` | relay4-local | — | [`Relay08/Pulse/build.py`](source/Relay08/Pulse/build.py) `1 save` | `Relay08/Pulse/Keel-R4-Pulse.blend` |
| `scan-pulse` | pulse | — | [`scan_R7.py`](source/scan_R7.py) | `R7-Keel-R4-Pulse.json` |
| `stage7` | R6 | scan-R6, scan-arc, scan-pass18, scan-pulse | [`stage_R7.py`](source/stage_R7.py) | `R7-stage.blend` |
| `R7` | stage7 | — | [`render_R7.py`](source/render_R7.py) `model-only` | `Keel-R7.blend` |
| `measure8` | R7 | — | [`measure_R8.py`](source/measure_R8.py) | `R8-Vigil.24.npy` |
| `R8` | R7 | measure8 | [`render_R8.py`](source/render_R8.py) `model-only` | `Keel-R8.blend` |
| `check8` | R8 | — | [`verify_R8.py`](source/verify_R8.py) | `R8-verified.json` |
| `R9` | R8 | check8 | [`render_R9.py`](source/render_R9.py) `model-only` | `Keel-R9.blend` |
| `check9` | R9 | — | [`verify_R9.py`](source/verify_R9.py) | `R9-verified.json` |
| `flat` | keel | arc | [`Mother01/restore_foredeck.py`](source/Mother01/restore_foredeck.py) `0 save` | `Mother01/Mothership-01-FlatDeck.blend` |
| `scan-flat` | flat | — | [`scan_R10.py`](source/scan_R10.py) | `R10-Mothership-01-FlatDeck.json` |
| `R10` | R9 | check9, scan-flat | [`render_R10.py`](source/render_R10.py) `model-only` | `Keel-R10.blend` |
| `dawn` | flat | — | [`Mother01/Dawn/rebuild.py`](source/Mother01/Dawn/rebuild.py) `3 save` | `Mother01/Dawn/Dawn.blend` |
| `index` | dawn | — | [`Departure-R11/index.py`](source/Departure-R11/index.py) | `Departure-R11/index.json` |
| `inspect` | dawn | R10 | [`Departure-R11/inspect_scene.py`](source/Departure-R11/inspect_scene.py) | `Departure-R11/dawn.json` |
| `metric` | R10 | index, inspect | [`Departure-R11/metric.py`](source/Departure-R11/metric.py) | `Departure-R11/Metric.blend` |
| `pads` | metric | — | [`Departure-R11/surface.py`](source/Departure-R11/surface.py) | `Departure-R11/pads.json` |
| `extract` | R10 | — | [`Voyage180/extract.py`](source/Voyage180/extract.py) | `Voyage180/palette.json` |
| `polish1` | metric | pads, extract | [`Departure-R11/build.py`](source/Departure-R11/build.py) `1` | `Departure-R11/R01.blend` |
| `polish2` | polish1 | pads, extract | [`Departure-R11/build.py`](source/Departure-R11/build.py) `2` | `Departure-R11/R02.blend` |
| `polish3` | polish2 | pads, extract | [`Departure-R11/build.py`](source/Departure-R11/build.py) `3` | `Departure-R11/R03.blend` |
| `polish4` | polish3 | pads, extract | [`Departure-R11/build.py`](source/Departure-R11/build.py) `4` | `Departure-R11/R04.blend` |
| `polish5` | polish4 | pads, extract | [`Departure-R11/build.py`](source/Departure-R11/build.py) `5` | `Departure-R11/R05.blend` |
| `R11` | polish5 | — | [`Departure-R11/deliver.py`](source/Departure-R11/deliver.py) | `Departure-R11/Keel-R11.blend` |
| `beacon` | R11 | — | [`Voyage180/beacon_mesh.py`](source/Voyage180/beacon_mesh.py) | `Voyage180/beacon/Mothership_0.bin` |
| `B36` | — | beacon | [`@Voyage180/voyage36/mesh.py`](source/Voyage180/voyage36/mesh.py) | `Voyage180/voyage36/assembly.npy` |
| `B37` | — | B36 | [`@Voyage180/voyage37/normals.py`](source/Voyage180/voyage37/normals.py) | `Voyage180/voyage37/optics.npy` |
| `grain` | — | — | [`@Voyage180/voyage37/surface.py`](source/Voyage180/voyage37/surface.py) | `Voyage180/voyage37/grain.npy` |
| `bake` | — | grain, beacon | [`@Voyage180/voyage39/bake.py`](source/Voyage180/voyage39/bake.py) | `Voyage180/voyage39/Ice-Color.png` |
| `B39-stage` | R11 | B37, bake | [`Voyage180/voyage39/merge.py`](source/Voyage180/voyage39/merge.py) | `Departure-R11/Keel-R11.B39-stage.blend` |
| `B39` | B39-stage | — | [`Voyage180/voyage39/refine.py`](source/Voyage180/voyage39/refine.py) | `Departure-R11/Keel-R11.B39-final.blend` |
| `probe` | B39 | — | [`Supply-B46/probe.py`](source/Supply-B46/probe.py) | `Supply-B46/Supply.npz` |
| `B46` | B39 | probe | [`Supply-B46/retrofit.py`](source/Supply-B46/retrofit.py) `final` | `Supply-B46/Keel-R11-B46.blend` |
| `solo` | B39-stage | — | [`Voyage180/voyage39/solo.py`](source/Voyage180/voyage39/solo.py) | `Mother01/Mothership-01-B39.blend` |
| `solo-refine` | solo | — | [`Voyage180/voyage39/refine.py`](source/Voyage180/voyage39/refine.py) | `Voyage180/voyage39/Solo-final.blend` |
| `solo39` | solo-refine | — | [`Voyage180/voyage39/frame.py`](source/Voyage180/voyage39/frame.py) | `Mother01/Mothership-01-B39.blend` |
| `scan46` | B46 | — | [`Mother01/B47/scan.py`](source/Mother01/B47/scan.py) | `Mother01/B47/fleet-source.json` |
| `scan39` | solo39 | scan46 | [`Mother01/B47/scan.py`](source/Mother01/B47/scan.py) | `Mother01/B47/solo-source.json` |
| `ribs` | — | scan39 | [`@Mother01/B47/ribs.py`](source/Mother01/B47/ribs.py) | `Mother01/B47/profiles.npz` |
| `solo47` | solo39 | ribs | [`Mother01/B47/make.py`](source/Mother01/B47/make.py) `save` | `Mother01/B47/Mothership-01-B47.blend` |
| `B47` | B46 | solo47 | [`Mother01/B47/install.py`](source/Mother01/B47/install.py) | `Mother01/B47/Keel-R11-B47.blend` |
| `B48` | B47 | — | [`Mother01/B48/build.py`](source/Mother01/B48/build.py) | `Mother01/B48/Keel-R11-B48.blend` |
| `B49` | B48 | — | [`Mother01/B49/build.py`](source/Mother01/B49/build.py) | `Mother01/B49/Keel-R11-B49.blend` |
| `B50` | B49 | — | [`Mother01/B50/build.py`](source/Mother01/B50/build.py) | `Mother01/B50/Keel-R11-B50.blend` |
| `B51` | B50 | — | [`Mother01/B51/build.py`](source/Mother01/B51/build.py) `save` | `Mother01/B51/Keel-R11-B51.blend` |
| `B52` | B51 | — | [`Mother01/B52/build.py`](source/Mother01/B52/build.py) | `Mother01/B52/Keel-R11-B52.blend` |
| `final` | B52 | — | [`credit_names.py`](source/credit_names.py) | `Keel-R11-B52.blend` |
| `verify` | final | — | [`check_final.py`](source/check_final.py) | `rebuild-report.json` |

## 其他分支 · Other branches

| 步骤 · Step | 打开 · Open | 另需 · Also needs | 脚本和参数 · Script and arguments | 主要输出 · Primary output |
|---|---|---|---|---|
| `attack4` | — | — | [`Triad/build.py`](source/Triad/build.py) `10 release` | `Triad/Triad.blend` |
| `R4` | R3 | attack4 | [`Triad/merge.py`](source/Triad/merge.py) | `Triad/Keel-R4.blend` |
| `attack6` | attack5 | — | [`Triad-R6/render.py`](source/Triad-R6/render.py) `8 save dry` | `Triad-R6/Triad-R6.blend` |
| `pass12` | pass11 | — | [`Vigil09/Pass12/src/make.py`](source/Vigil09/Pass12/src/make.py) | `Vigil09/Pass12/Vigil-24-Pass12.blend` |
| `pass13` | pass11 | — | [`Vigil09/Pass13/src/make.py`](source/Vigil09/Pass13/src/make.py) | `Vigil09/Pass13/Vigil-24-Pass13.blend` |
| `pass14` | pass11 | — | [`Vigil09/Pass14/src/make.py`](source/Vigil09/Pass14/src/make.py) | `Vigil09/Pass14/Vigil-24-Pass14.blend` |
| `pass15` | pass11 | — | [`Vigil09/Pass15/src/make.py`](source/Vigil09/Pass15/src/make.py) | `Vigil09/Pass15/Vigil-24-Pass15.blend` |
| `pass16` | pass11 | — | [`Vigil09/Pass16/src/make.py`](source/Vigil09/Pass16/src/make.py) | `Vigil09/Pass16/Vigil-24-Pass16.blend` |
| `pass17` | pass11 | — | [`Vigil09/Pass17/src/make.py`](source/Vigil09/Pass17/src/make.py) | `Vigil09/Pass17/Vigil-24-Pass17.blend` |
