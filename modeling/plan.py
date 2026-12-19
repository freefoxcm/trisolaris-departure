"""Build recipes. Each step runs in a fresh Blender process in a private working copy."""

steps = {}


def add(key, source, script, args, output, *needs):
    steps[key] = (source, script, args, output, needs)


for tag in ("KE", "JL", "LF"):
    add(tag, "", f"keel_{tag}.py", "", f"Keel-{tag}-rebuilt.blend")

add("R1-merge", "KE", "assemble_review_R1.py", "", "Keel-R1.blend", "JL", "LF")
add("R1", "R1-merge", "local_review_R1.py", "", "Keel-R1-Fleet.blend")
add("R2", "R1", "render_R2_review.py", "model-only", "Keel-R2.blend")
add("R3", "R2", "build_R3.py", "", "Keel-R3.blend")
add("attack4", "", "Triad/build.py", "10 release", "Triad/Triad.blend")
add("R4", "R3", "Triad/merge.py", "", "Triad/Keel-R4.blend", "attack4")
add("attack5", "", "Triad-R5/build.py", "8 release", "Triad-R5/Triad-R5.blend")
add("R5", "R3", "Triad-R5/merge.py", "", "Triad-R5/Keel-R5.blend", "attack5")
add("attack6", "attack5", "Triad-R6/render.py", "8 save dry", "Triad-R6/Triad-R6.blend")
add("R6", "R5", "Triad-R6/render.py", "8 save fleet dry", "Triad-R6/Keel-R6.blend")

add("mother", "R3", "Mother01/yard.py", "8 save", "Mother01/Mothership-01.blend")
add("aft", "mother", "Mother01/relocate.py", "", "Mother01/Mothership-01-Aft.blend")
add("open", "aft", "Mother01/clear_forward.py", "build", "Mother01/Mothership-01-OpenDeck.blend")
add("cut", "open", "Mother01/bay_cut.py", "", "Mother01/cutaway.blend")
add("hangar", "cut", "Mother01/bay.py", "", "Mother01/Mothership-01-Hangar.blend")
add("deck", "hangar", "Mother01/layout.py", "", "Mother01/Mothership-01-Deck.blend")
add("wells", "deck", "Mother01/triple_cut.py", "", "Mother01/three-wells.blend")
add("triple", "wells", "Mother01/triple.py", "", "Mother01/Mothership-01-Triple.blend")
add("keel", "triple", "Mother01/hammer_v2.py", "audit save", "Mother01/Mothership-01-Keel.blend")
add("arc", "keel", "Mother01/loft_refine.py", "10 save", "Mother01/Mothership-01-Arc.blend")
add("flat", "keel", "Mother01/restore_foredeck.py", "0 save", "Mother01/Mothership-01-FlatDeck.blend", "arc")
add("dawn", "flat", "Mother01/Dawn/rebuild.py", "3 save", "Mother01/Dawn/Dawn.blend")

add("vigil", "mother", "Vigil09/source/make.py", "4 save", "Vigil09/Vigil-24.blend")
add("pass11", "vigil", "Vigil09/Pass11/src/make.py", "11 save", "Vigil09/Pass11/Vigil-24-Pass11.blend")
for rev in range(12, 19):
    add(f"pass{rev}", "pass11", f"Vigil09/Pass{rev}/src/make.py", "", f"Vigil09/Pass{rev}/Vigil-24-Pass{rev}.blend")

add("relay", "", "Relay08/make.py", "2 save", "Relay08/Egret-08.blend", "R3")
add("relay-local", "relay", "Relay08/localize.py", "", "Relay08/Egret-08.blend")
add("relay4", "R3", "Relay08/join.py", "", "Relay08/Keel-R4.blend", "relay-local")
add("relay4-local", "relay4", "Relay08/localize.py", "", "Relay08/Keel-R4.blend")
add("pulse", "relay4-local", "Relay08/Pulse/build.py", "1 save", "Relay08/Pulse/Keel-R4-Pulse.blend")

for key in ("R6", "arc", "pass18", "pulse"):
    name = steps[key][3].split("/")[-1].replace(".blend", ".json")
    add("scan-" + key, key, "scan_R7.py", "", "R7-" + name)
add("stage7", "R6", "stage_R7.py", "", "R7-stage.blend", "scan-R6", "scan-arc", "scan-pass18", "scan-pulse")
add("R7", "stage7", "render_R7.py", "model-only", "Keel-R7.blend")
add("measure8", "R7", "measure_R8.py", "", "R8-Vigil.24.npy")
add("R8", "R7", "render_R8.py", "model-only", "Keel-R8.blend", "measure8")
add("check8", "R8", "verify_R8.py", "", "R8-verified.json")
add("R9", "R8", "render_R9.py", "model-only", "Keel-R9.blend", "check8")
add("check9", "R9", "verify_R9.py", "", "R9-verified.json")
add("scan-flat", "flat", "scan_R10.py", "", "R10-Mothership-01-FlatDeck.json")
add("R10", "R9", "render_R10.py", "model-only", "Keel-R10.blend", "check9", "scan-flat")


add("index", "dawn", "Departure-R11/index.py", "", "Departure-R11/index.json")
add("inspect", "dawn", "Departure-R11/inspect_scene.py", "", "Departure-R11/dawn.json", "R10")
add("metric", "R10", "Departure-R11/metric.py", "", "Departure-R11/Metric.blend", "index", "inspect")
add("pads", "metric", "Departure-R11/surface.py", "", "Departure-R11/pads.json")
add("extract", "R10", "Voyage180/extract.py", "", "Voyage180/palette.json")
for n in range(1, 6):
    add(f"polish{n}", "metric" if n == 1 else f"polish{n-1}", "Departure-R11/build.py",
        str(n), f"Departure-R11/R{n:02}.blend", "pads", "extract")
add("R11", "polish5", "Departure-R11/deliver.py", "", "Departure-R11/Keel-R11.blend")

# A leading @ runs a numerical helper in the host Python environment.
v = "Voyage180/"
b = v + "voyage39/"
add("beacon", "R11", v+"beacon_mesh.py", "", v+"beacon/Mothership_0.bin")
add("B36", "", "@"+v+"voyage36/mesh.py", "", v+"voyage36/assembly.npy", "beacon")
add("B37", "", "@"+v+"voyage37/normals.py", "", v+"voyage37/optics.npy", "B36")
add("grain", "", "@"+v+"voyage37/surface.py", "", v+"voyage37/grain.npy")
add("bake", "", "@"+b+"bake.py", "", b+"Ice-Color.png", "grain", "beacon")
add("B39-stage", "R11", b+"merge.py", "", "Departure-R11/Keel-R11.B39-stage.blend", "B37", "bake")
add("B39", "B39-stage", b+"refine.py", "", "Departure-R11/Keel-R11.B39-final.blend")
add("solo", "B39-stage", b+"solo.py", "", "Mother01/Mothership-01-B39.blend")
add("solo-refine", "solo", b+"refine.py", "", b+"Solo-final.blend")
add("solo39", "solo-refine", b+"frame.py", "", "Mother01/Mothership-01-B39.blend")
add("probe", "B39", "Supply-B46/probe.py", "", "Supply-B46/Supply.npz")
add("B46", "B39", "Supply-B46/retrofit.py", "final", "Supply-B46/Keel-R11-B46.blend", "probe")
m = "Mother01/B47/"
add("scan46", "B46", m+"scan.py", "", m+"fleet-source.json")
add("scan39", "solo39", m+"scan.py", "", m+"solo-source.json", "scan46")
add("ribs", "", "@"+m+"ribs.py", "", m+"profiles.npz", "scan39")
add("solo47", "solo39", m+"make.py", "save", m+"Mothership-01-B47.blend", "ribs")
add("B47", "B46", m+"install.py", "", m+"Keel-R11-B47.blend", "solo47")
for n in range(48, 53):
    add(f"B{n}", f"B{n-1}", f"Mother01/B{n}/build.py", "save" if n == 51 else "",
        f"Mother01/B{n}/Keel-R11-B{n}.blend")
add("final", "B52", "credit_names.py", "", "Keel-R11-B52.blend")

add("verify", "final", "check_final.py", "", "rebuild-report.json")
