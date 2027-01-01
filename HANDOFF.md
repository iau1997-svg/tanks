# Hand-off: build the other seven vehicles

The user approved the M1A2 sample ("Build the rest"). Build, to the same standard, in this order:
T-72B3, T-90M, Leopard 2A6, M2A3 Bradley, BMP-3, Stryker M1126, BTR-82A. None is started; only research is done.
Commit after each finished vehicle, so a stopped run loses nothing.

## What the user wants
- Hyper-realistic, detailed, finished work. No half-done hand-offs, no unchecked claims. Plain, brief language.
- Same deliverables per vehicle as `vehicles/m1a2-abrams/`: web GLB with 4 levels, collision GLB, `FACTS.md`, `stats.json`, `pictures/` (6), entry in `vehicles/index.json`; README and CREDITS updated. Detail must hold at 3 m. Real scale; report measured differences.
- No paid APIs, no image generation. Everything from scratch. Never take models or textures from games. Ask before downloading assets. Limited usage: work directly; at most 5 subagents, and only if really worth it.
- Say plainly what is guessed or untested (Unity, Unreal and Godot are untested).

## Setup
`./setup.sh` (Linux: clang, `pip install numpy pillow manifold3d`, a condensed bold font such as fonts-dejavu). Then `python3 src/build.py m1a2 m1a2-abrams` as a smoke test: LOD0 must be 92,820 triangles. `src/simd_compat.h` replaces Apple's simd header; it was tested on the Mac with FORCE_COMPAT, never on Linux itself.
Pictures: `python3 src/devserve.py` serves http://localhost:8841/viewer/?shot and `window.VW.shot([cam],[target],fov,w,h,'name.png')` saves to `build/shots/`. Headless Chromium with software WebGL should work but is untried. Options: `VW.lod(n)`, `VW.set('tur'|'gun'|'hat'|'sun'|'spd',value)`, `&glb=../path.glb`.
Large files (`lods/`, the 4096 GLB) are git-ignored. Commit the web and collision GLBs; the rest is rebuilt on the Mac.

## How the code works
`geo.py` shapes; `kit.py` the Build collector (`add(keep=last level)`, `det` = bake-only detail, `both` = mirrored, `bolts`, `weld`); `m1a2.py` the vehicle; `build.py` cull, unwrap, bake, paint, GLB; `export.py` track solver and node tree; `measure.py` checks the finished file. Model space: X forward, Y left, Z up, ground z=0.

## Generalise first (M1-only assumptions)
- `export.track_path`: road wheel radius .3175 is hard-coded; `assemble` reuses the road wheel as idler (the others need their own idler); roller count comes from `ROLL`.
- `build.py`: wheelRadius .3175 in extras; PROTO offsets/CLS; no-track vehicles (Stryker, BTR) need `link` and the track skipped, and steering nodes for the front two axles.
- `paint.cpp`: tan palette, wheel radii (.10, .24, .3178), exhaust soot box and muzzle position are M1 numbers; move them to a per-vehicle parameter file. Scheme 1 is an untested 3-colour camouflage. Tyres of the 8x8s need their own class.
- `measure.py`: all reference figures are M1; move them into each vehicle module.
- `vehicle.js`: wheel, idler and sprocket radii come from root extras; add idler radius and `steer` for wheeled vehicles.
- Move shared parts out of `m1a2.py` into `parts.py`: M2HB, M240, periscopes, antennas, cable, grilles, stowage.
Rebuild the M1A2 afterwards and check it still looks the same.

## Lessons from the M1A2
- Look at every level of detail: dropped collars left gaps in the gun, and dropped mounts left guns floating. Keep supports as long as what they hold, and extend neighbours at low levels.
- Big plates must be truly flat, or the hull pokes through applique armour.
- Hatches are baked in their own space, or their undersides come out black. Add a dark disc under each.
- Keep polka-dot chips, over-lumpy welds and strong streaks off small parts.

## Published figures (metres)
| | Hull length | Length, gun forward | Width | Height | Other |
|---|---|---|---|---|---|
| T-72B3 | see note | see note | see note | see note | 6 wheels, 3 rollers, rear sprocket |
| T-90M | 6.86 | 9.53 (T-90A figure; others say 9.63) | 3.78 | 2.23 roof | clearance .45-.50 |
| Leopard 2A6 | 7.72 | 10.97 | 3.75 (KNDS: 3.77) | 2.64 roof, 3.0 overall | clearance .54; 7 wheels, 4 rollers |
| M2A3 | 6.55 | gun inside hull length | 3.28 (3.6 with armour tiles) | 3.38 (2.98 in other sources) | clearance about .4 |
| BMP-3 | 6.715 | 7.14 | 3.15 tracks, 3.23 overall | 2.30 roof, 2.65 overall | clearance .45 |
| Stryker | 6.95 | - | 2.72 | 2.64 | 8x8 |
| BTR-82A | 7.65 (maker: 7.58) | - | 2.90 (maker: 2.985) | 2.80 (maker: 2.725) | wheelbase 4.4, track 2.41, clearance .475, tyres 13.00-18 |

Pages found: globalsecurity.org t-90m-proryv-3-specs and t-90-specs; knds.com leopard-2-a6; fighting-vehicles.com ?p=2282; armyrecognition.com bradley-m2a3; redstar.gr bmp-3m; afvdatabase.com/usa/m1126icv.html; roe.ru btr-82a; globalsecurity.org btr-82-specs. All but afvdatabase's M1 page were read only as search summaries, so open them before citing.
T-72B3: no figures were looked up. From memory, unsourced: hull 6.86-6.95, gun forward 9.53, width 3.59, roof 2.23. Also from memory, unsourced: T-72/T-90 wheel 0.75 and track 0.58; Leopard wheel 0.70, track 0.635; Bradley track 0.533; BMP-3 track 0.38. Find a source or mark as unsourced.

## Readings from scale drawings
Site: https://www.the-blueprints.com/blueprints/tanks/<path>. Look only; do not copy them into the repo. Units below are percent of image width, both axes (y runs down from the top). Divide by the scale for metres. Read by eye, about +/- 0.3 units. Re-check each scale against wheel size, length and width before relying on it.

**T-90MS, `tanks-t/67212/view/t_90ms/`, about 9.65 units per metre** (T-90M differs a little: compare with photos)
Side, facing left: muzzle 3, hull front 26.5, ground y 67.9. Wheels x 38.5, 46, 53.7, 61, 68.5, 76.2, diameter 7.2. Idler (31.5, 61), sprocket (83.7, 60.7). Gun axis y 51.4, turret roof y 48, deck y 55. Side skirts from x 34 to 70, y 55 to 63.5 with a scalloped lower edge, 5 joints at 40, 46, 52, 58, 64; slat screen x 70.5 to 94. Turret x 44 to 86, rear box basket 85 to 91. Commander's sight at 57-62, remote machine gun at 72-80 up to y 40. Fuel drum behind, end at 95.5.
Top, centre y 88.5: arrow-shaped turret armour from (46, 82 and 95) out to (55.5, 71.5 and 105.5), then narrowing to (86, 79 and 98). Front: width 10.5 to 47.

**T-72B, `tanks-t/80092/view/t_72b/`, about 7.8 units per metre along the length** (its width does not match this scale, so use published width; T-72B3 differs: see photos)
Side, facing right: hull 1 to 52.5, muzzle 75, ground y 40.5. Wheels x 12, 18.2, 25, 31, 37, 43.8 (rear to front, uneven gaps), diameter 5.9. Sprocket (6, 35), idler (48.5, 35). Turret 15 to 36.5, roof y about 24.5, gun axis y 27.2.
Top, centre y 57.7: round cast turret about 18 to 36; commander's cupola (23, 61.5), gunner's hatch (23, 54).

**T-72B3 photos:** smooth cast turret with separate wedge ERA boxes on each front quarter (three or four, gaps between), long ribbed stowage boxes round the rear, Sosna-U sight box on the left front roof, NSVT on the cupola, wind mast, snorkel tube at the rear left, two fuel drums on curved rear brackets, unditching log, plain rubber-look side skirts, 6 large wheels with thin rims, olive green. 

**Leopard 2A6, `tanks-k-l/78020/view/leopard_2a6/`, about 6.0 units per metre** (48.2 to 97.5 includes fittings; length gun forward 31 to 97)
Side, facing left: hull about 49 to 97, ground y 23.3. Wheels x 58, 63, 67.8, 73, 78.2, 83.5, 89, diameter 4.2. Idler (52, 18), sprocket (93, 18). Gun axis y 10.8, turret roof y about 8, commander's sight up to 5.
Top, centre y 39.8: hull y 28.5 to 51.5; two round cooling fans at (93, 36) and (93, 43.5). Wedge turret front from x 55.5; hatches (73.5, 36) and (73.5, 43).
Second drawing `tanks-k-l/33108/...`, about 8.7 units per metre: muzzle 2, hull 30 to 96, turret wedge tip 36, rear 87.5; skirts y 18.5 to 23.5, heavy front section x 30 to 50.
Photos: 3-colour NATO camouflage, flat spaced wedge armour, sights behind the left cheek, MG3 on the loader's ring, 8 smoke tubes a side in two rows, heavy front skirts with a step, spare track links on the glacis, German cross on the turret side, convoy cross at the rear, ribbed rear plate.

**M2 Bradley, `tanks-m/62861/view/m2_bradley/`, about 12.8 units per metre** (hull 6 to 90)
Side, facing left: ground y 43. Wheels x 22, 32, 42.3, 55.3, 64.7, 74.5, diameter 8.1, a wider gap between the 3rd and 4th. Front sprocket (10.5, 32), rear idler (83.5, 34.5). Hull top y 16 (rear), glacis from (7, 25) to (30, 15). Turret 41 to 74, y 5.5 to 13.5; gun axis y 9.2, muzzle 17.5.
Top, centre about y 70.5, hull 49.5 to 92: driver's hatch front left (31, 80), turret ring centre about (60, 69), rear cargo hatch x 74.5 to 88. TOW launcher box on the turret's left side.
M2A3 `tanks-m/69769/...` (reactive tiles fitted; model the plain M2A3): turret 38 to 71 with the gun tip at 16.5; commander's independent viewer on the right rear roof; two bolted side armour rows split at y 35.5 and 40.5; hull tail boxes both sides of the ramp. Ramp with an oval door. Tan. Sprocket is at the FRONT.

**BMP-3, `tanks-b/69530/view/bmp_3/`, about 8.3 units per metre** (hull 2 to 61)
Side, facing right: ground y 62.5. Wheels x 12.2, 19, 25, 31.5, 39.7, 46, diameter 4.7. Rear sprocket (7, 57), front idler (53.5, 56). Flat deck y 47 to 48, prow point (60.5, 49.5), nose back to (57, 55). Turret 25.5 to 43, roof y 43; gun axis y 45.3, muzzle 63.5.
Top, centre y 15.5: turret centre (34, 15.5), radius about 8.5; driver (46, 15.5), two bow gunners' hatches (46, 8) and (46, 22); engine grille at the rear right corner. Front: width 71.5 to 97.5.
Photos: 100 mm gun with a 30 mm barrel beside it on the right, full-length rounded inflatable-look mudguards, long exhaust slot low on the rear side, two big rear doors, trim vane on the prow, water jets. Dark green.

**Stryker, `tanks-m/69749/view/m1126_stryker/`, 13.4 units per metre (the drawing has its own scale bar: 1 m = 13.4)**
Side, facing left: body 2.5 to 96.5, ground y 41.5. Axles x 23.5, 40, 58.5, 74.7 at y 34, tyre diameter 15.2. Roof y 12.5, belt line y 24.8. Nose: tip (3, 23), lower front slopes to (14.5, 33), glacis up to (33, 12.5). Rear face from (96, 12.5) to (94, 24.5), lower rear bevel to (90, 33). Weapon station at x 43 to 53, muzzle 32, up to y 1.5.
Top, centre y 66.5, half width about 17.3: driver front left (26, 73); commander's ring (56.5, 61); rear roof hatches at 80 to 93. Rear ramp with a small door. Rhino-look bolt pattern over all plates. Green.

**BTR-80A, `tanks-b/15780/view/btr_80a/`, about 12.8 units per metre** (body 1.5 to 98.5)
Side, facing left: axles x 23, 41, 63, 81.3 at y 30, tyre diameter 15, ground y 37.5. Roof y 12.5, belt line y 20, prow tip (1.5, 19), lower bow to (14, 30). Turret 30 to 52 with its cone base at y 12.5 and roof about y 7; BTR-82A gun cradle sits above the roof, gun axis y 5.3, muzzle 12. Side door between axles 2 and 3 at x 48 to 57.
Top from `tanks-b/77881/view/btr_80/`: six-sided body, sides leaning in above and below the belt line; two rear silencers along the upper rear edges; eight roof panels over the engine.
Photos: olive green, white numbers, folded trim vane on the bow, two windscreens with covers, big headlamps, tow cable on the bow, external boxes at the rear sides.

## Photos used for looking (Wikimedia Commons file names)
T-72B3 - TankBiathlon2013-09.jpg; T-72B3 mod. 2014 - TankBiathlon14part1-20/-25/-28/-33.jpg; T-90M.jpg; Army-2023 vehicle showcase 01.jpg; Leopard 2A6 tank - ILÜ 2012.jpg; Leopard 2A6 with new smoke dispenser.jpg; Combined Resolve VI (26606166754).jpg; Combined Resolve VI 160518-A-KM292-008.jpg; Combined Resolve XII 190815-A-VR275-1052.jpg; BMP-3 infantry fighting vehicle at Engineering Technologies 2012 01/03/04.jpg; Stryker ICV front q.jpg; BTR-82A - TankBiathlon14part2-63/-64.jpg; BTR-82A (1) to (6).jpg

## Done means
All seven built, measured and looked at from front, side, rear, above and close up at every level, next to the photos; the viewer lists all eight and each one's turret, gun, wheels or tracks and hatches move; docs updated; everything committed and pushed. Finish with a short plain report: counts, measured differences, and what is guessed or unchecked.
