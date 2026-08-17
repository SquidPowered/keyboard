# Choc V1 Split Keyboard Case

`keyboard_case.py` generates separate cases and faceplates for a hand-wired,
wireless 4x6 split keyboard. Each half has an ortholinear Choc V1 matrix with
column stagger, a three-key thumb cluster, a palm key on the pinky side, and an
electronics bay on its inner edge. The right half also has a removable
trackball holder, and the left half has a PS2-style joystick module.

## Defaults

- 4 rows by 6 columns per half
- 3-key lower-inner thumb fan, for 27 keys per half
- 1 lower-outer palm key with clearance for a 36 x 25.5 mm (2U x 1.5U) keycap
- 28 keys per half in total
- Right-side 34 mm spherical trackball socket with three 2.5 mm bearing pockets
- 32 mm right-faceplate trackball opening over the unchanged 30 mm holder seat
- 8 x 12 mm capsule-shaped PMW3610 optical aperture to limit debris ingress
- Separate trackball holder secured to four M2 heat-set posts in the right case
- 32 mm PMW3610 board mount with two M2 heat-set inserts and underside pin gap
- Left-side 34 x 26 x 22 mm PS2-style joystick module mount
- 24 mm joystick opening offset 1.5 mm toward the left mounting holes
- Four M3 heat-set bosses on a 24 x 20 mm nominal pattern; right pair 2.1 mm out
- Matching 26 mm case height on both halves
- 18 x 17 mm Choc V1 key spacing
- 13.8 x 13.8 mm Choc V1 switch cutouts
- 2.5 mm faceplate, relieved to 1.5 mm around each Choc switch cutout
- 26 mm tall cases with 2 mm floors
- Rails for an 18 x 34 mm controller and tabs for a 50 x 35 mm LiPo
- Six M2 faceplate screws into top-installed heat-set inserts per half

Check the dimensions of the physical switches, keycaps, controller, battery,
and printer before manufacturing. The component dimensions and all important
case dimensions are fields on `KeyboardParameters` near the top of the script.

## Generate Files

Install CadQuery 2, then run:

```bash
python keyboard_case.py
```

This writes STEP and STL files to `exports/`. Export options are available:

```bash
python keyboard_case.py --format stl --side right --output-dir exports
```

The script can also be opened directly in CQ-editor. It previews the right case
with its faceplate raised above it.

## Assembly Notes

The faceplates attach to integral posts with M2 screws and heat-set inserts.
The default insert pockets are 3.2 mm diameter and 4 mm deep, opening from the
top of each case. Tune them to the selected inserts and printer.
Each faceplate is 2.5 mm thick for stiffness. A 15.8 mm square underside relief
around every switch leaves a local 1.5 mm mounting thickness for Choc V1 clips.
The controller rests directly on the internal floor between its locating rails;
the bottom of the rear USB-C opening is flush with that floor surface.
On both halves, the 50 x 35 mm battery sits beside the controller with its 50 mm
edge against the rear wall. Centered 10 mm wide, 6 mm tall tabs retain its other
three sides with 0.6 mm total clearance. The battery envelope clears the nearby
faceplate post by 2 mm. Protect the battery from switch pins and hand-wired
joints with insulation.
Install M2 heat-set inserts from below into the holder's
3.2 mm blind pockets at 6 and 12 o'clock. The PMW3610 board mounts sensor-side
up with screws entering from its underside. Both board mounts are shifted 2 mm
toward the rear to align the off-center optical sensor with the ball. An 8 mm case-floor gap leaves room
for pins at 3 and 9 o'clock. Four additional recessed M2 screws secure the
holder flange to 3.2 mm x 4 mm heat-set pockets in the right case. The space beneath the
spherical holder remains open for wiring. The board bosses terminate against
the outside spherical contour, are capped flush with the holder top, and the ball-facing surface is cut last to keep
it smooth. The three bearing pockets are rotated away from the board screws and
have 0.1 mm diametral clearance; tune all insert, screw, and bearing clearances
for the printer and hardware before manufacturing.
The joystick PCB screws onto four M3 heat-set bosses whose mounting plane sits
17 mm below the left faceplate, leaving 7 mm above the case floor. The defaults
assume a 34 x 26 mm PCB, 24 x 20 mm hole pattern, and 22 mm total module
height; verify these dimensions against the physical module before printing.
