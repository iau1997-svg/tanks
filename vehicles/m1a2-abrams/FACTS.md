# M1A2 SEP Abrams: fact sheet

Variant modelled: M1A2 SEP (V1) with the M2HB .50 cal at the commander's station, desert tan. Not the later SEPv2/v3 with the remote weapon station.

## Published figures used
Source: AFV Database, M1A2 section, https://afvdatabase.com/usa/m1abrams.html (cites Hunnicutt and the Army TM 9-2350 manuals). Turret roof height (93.5 in) is from the GlobalSecurity M1 table, https://www.globalsecurity.org/military//systems/////ground/m1-specs.htm, read only as a search-result summary.

- Length without gun 311.7 in (7.917 m); gun overhang 75.2 in (1.91 m); width over skirts 144 in (3.658 m)
- Height over .50 cal 113.6 in (2.885 m); turret roof 93.5 in (2.375 m); fire height 74.5 in (1.89 m); ground clearance 17 in (0.432 m)
- 7 road wheels a side, 2 return rollers, 11-tooth rear sprocket, adjustable front idler
- T158 track: 25 in (0.635 m) wide, 7.625 in (0.1937 m) pitch, 78 shoes a side, 180.1 in (4.575 m) on the ground; tread 112 in (2.845 m)
- Gun -10 to +20 degrees, turret 360 degrees

Positions of everything else (wheel spacing, turret plan, sights, racks, hatches) were measured off a scale drawing, https://the-blueprints.com/blueprints/tanks/tanks-m/72169/view/m1a2_sep_abrams, at 142 px per metre. On that drawing the wheel diameter, track contact length and overall length all agree with the published figures. Details were checked by eye against US Army photographs on Wikimedia Commons (https://commons.wikimedia.org/wiki/Category:M1A2_Abrams). Neither the drawing nor the photos are in the model or its textures.

## Measured on the finished file (`python3 src/measure.py`)
```
                                         model    real    diff      %
Hull length, without gun                 7.948   7.917  +0.031   +0.4
Overall length, gun forward              9.833   9.827  +0.006   +0.1
Gun overhang past the hull               1.885   1.910  -0.025   -1.3
Width over skirt plates                  3.658   3.658  +0.000   +0.0
  including hinges                       3.700   3.658  +0.042   +1.1
Height to turret roof plate              2.375   2.375  -0.000   -0.0
  highest lid or handle on the roof      2.442   2.375  +0.067   +2.8
Height over .50 cal                      2.897   2.885  +0.012   +0.4
Fire height (bore axis)                  1.890   1.890  +0.000   +0.0
Road wheel diameter                      0.632   0.635  -0.003   -0.5
Track width                              0.635   0.635  -0.000   -0.0
Tread, track centre to centre            2.845   2.845  +0.000   +0.0
Track on the ground (wheel 1 to 7)       4.573   4.575  -0.002   -0.0
Ground clearance                         0.432   0.432  +0.000   +0.0
```
The road wheel figure is the 30-sided wheel's flat-to-flat height; its radius is exact.

## Known differences and guesses
- The front idler sits about 14 cm further back than on the drawing, so that exactly 78 shoes close the loop. It is mostly hidden by the skirt.
- Guessed, because no clear reference was found: engine deck grille layout, belly, suspension arms, and the cooling unit's vents.
- Simplified: machine gun mounts, smoke launcher brackets, sprocket hole shape, track shoes (every shoe is identical).
- No interior. Open hatches show a dark disc.
- The unit markings, registration number and barrel name are invented.
