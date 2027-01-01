# Vehicle library

Real-world military vehicles for games. Metres, +Y up, +Z forward, ground at y = 0.

## See them
```bash
python3 serve.py
```
Then open http://localhost:8842/viewer/. Drag to turn, scroll to zoom, right-drag or Shift-drag to move.

## Files for each vehicle
| File | Use |
|---|---|
| `m1a2_abrams_web.glb` (12.9 MB) | Browser games. All four levels; textures 2048, 1024, 1024, 512 |
| `m1a2_abrams.glb` (23.1 MB) | Desktop engines. Textures 4096, 2048, 1024, 512 |
| `lods/` | One file per level, for engines that want them apart |
| `m1a2_abrams_collision.glb` | 12 convex shapes, 286 triangles |
| `FACTS.md`, `pictures/` | Sources, measured differences, renders |

| Level | Triangles | Draw calls | Suggested from |
|---|---|---|---|
| LOD0 | 92,820 | 34 | 0 m |
| LOD1 | 35,915 | 34 | 14 m |
| LOD2 | 12,745 | 30 | 35 m |
| LOD3 | 4,272 | 25 | 90 m |

Each level has one material: base colour, normal, and packed occlusion/roughness/metal.
The GLB with all levels holds four copies of the tank on top of each other. Show one at a time, or use `lods/`.

## Use in three.js
```js
import {loadVehicle} from './vehicle.js';
const tank = await loadVehicle(new GLTFLoader(), 'vehicles/m1a2-abrams/m1a2_abrams_web.glb');
scene.add(tank.root);
// every frame
tank.turret = 30;     // degrees, positive turns left
tank.gun = 10;        // degrees up (real limits -10 to 20)
tank.speed = 8;       // metres per second; drives wheels, sprockets and tracks
tank.steer = 0.2;     // -1 to 1, left to right track difference
tank.hatches = 0;     // 0 shut, 1 open
tank.update(dt, camera);   // also picks the level of detail
```
`vehicle.js` animates the parts. Moving `tank.root` over the ground is up to your game.

## Parts, for any engine
Names end in `_LOD0` to `_LOD3`. Axes are glTF axes (X = vehicle's left).

- `turret`: turn about Y. `gun` (inside it): turn about X, negative is up.
- `wheel_1..7_L/R`, `idler_L/R`, `roller_1..2_L/R`, `sprocket_L/R`: spin about X. Distance / 0.3175 radians for wheels; one sprocket tooth (1/11 turn) per 0.19368 m.
- `track_L/R`: a shape key (morph target) called `advance`. Run it 0 to 1 over 0.19368 m of travel, then jump back to 0; every shoe has moved up one place. LOD3 uses double steps (0.38736 m).
- `hatch_commander`, `hatch_loader` (X, about -95 degrees), `hatch_driver` (Y, about -75 degrees).
- `mg_commander`, `mg_loader`, `citv` (the commander's sight) have pivots too. `stowage` can be hidden.

Not included: suspension travel. The wheels can be moved, but the track will not follow them.

## Checked and not checked
Loaded, animated and looked at in three.js r180. The file's structure, normals, tangents and texture coordinates were checked by script, and it also opens in the Python library trimesh. **Not tried in Unity, Unreal or Godot**, which are not on this Mac. It uses only standard glTF 2.0 with no extensions.

## Rebuild
```bash
./setup.sh
```
```bash
python3 src/build.py m1a2 m1a2-abrams
```
About 3 minutes. After one full build, add `--paint` to redo only the paint (about 15 seconds). Shapes are in `src/m1a2.py`, paint in `src/paint.cpp`. Needs Python with numpy, Pillow and manifold3d.
