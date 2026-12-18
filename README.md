# Screw-clamp sink rinser

Five printed parts fit around a pull-down faucet. Hold the teal body still and turn the orange collar clockwise, looking down from the faucet toward the sink. As the collar screws down, its inner slope squeezes twelve flexible TPU fingers around the bottom of the head. Turn it back to release. Leave the parts together between uses.

![A 43 mm faucet with the rinser attached on the left and the five printed parts separated on the right](pull_down/assembly.png)

**Prototype for a round 40–46 mm outlet.** The same print adjusts across that target range. Your 43 mm head is near the middle. Grip comes from friction and the flare at the bottom of the faucet. A smooth, straight or wet head can slip. The clamp force, durability, spin and spray coverage still need physical testing. Support the head and rinser by hand.

![Section at first contact on the 43 mm example showing collar travel, finger movement, printed threads and lower drains](pull_down/cutaway.png)

**Keep the eight bottom drains open.** The upper wall has no side holes. Excess water drains around the funnel outside the rotor. The clamp is for holding the device. It has no pressure rating. Do not seal the cup, obstruct the drains or connect the printed parts to a pressurized supply. For scale, even 5 psi on a sealed 43 mm face would produce about 11 lbf of separating force. The section shows the nominal printed profiles and an estimated finger shape. The water paths are illustrative.

## View the design

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run from the project root. The first run installs the locked Python 3.12 environment.

| Command | What opens |
| --- | --- |
| `uv run pulldown.py --view` | OCP CAD Viewer with five independently selectable parts |
| `uv run pulldown.py --view assembly` | Interactive browser view with the faucet and an exploded assembly |
| `uv run pulldown.py --view assembly --no-open` | Saves `pull_down/view-standard.html` for offline use |
| `uv run pulldown.py --view ocp --no-open` | Uses a running OCP viewer or prints a local viewer URL without opening a browser |

**OCP** shows the unloaded parts in assembly position, like [mount.step](pull_down/mount.step). Hide the screw collar in the model tree to see the fingers. Use the Clip tab to inspect the water passages. An open OCP CAD Viewer in VS Code can receive the model. Otherwise the included standalone viewer runs locally, normally at `http://127.0.0.1:3939`. Keep that terminal running and press Ctrl+C to stop the local server.

**Assembly** starts fitted to the 43 mm example. Try **Open**, **40 mm**, **43 mm**, **46 mm**, **Exploded** and **Below**. Drag to rotate, scroll to zoom and click the legend to hide a part. The bronze head, black button envelope and TPU flex are estimates. Open the saved HTML in a WebGL browser offline. The original `--view --no-open` command still saves HTML.

Add `--pattern steep` or `--pattern reach` to either viewer command to change the rotor.

## Print list

[Print and assembly guide](pull_down/print-guide.pdf) · [Parts checklist](pull_down/parts-list.pdf) · [CSV](pull_down/parts-list.csv)

Only PETG and flexible TPU filament are needed. There are no O-rings, metal fasteners, tubes or bought fittings. Print each plate once. The short test socket stays off the finished rinser.

| Plate | Material | Parts |
| --- | --- | --- |
| 1 · [Dry fit](pull_down/dry_fit.3mf) | PETG | Threaded test socket and the actual screw collar |
| 2 · [Flexible grip](pull_down/liner_tpu.3mf) | TPU, try 95A | One slotted insert, also called a collet |
| 3 · [Rinser](pull_down/rinser.3mf) | PETG | Catcher with integral shaft, standard rotor and snap clip |

Use the 3MFs as geometry and select your printer and material profiles. All fit a 180 × 180 mm bed. Individual STLs are in `pull_down/`. Start with a 0.4 mm nozzle, 0.16 mm layers and four walls. The outer collar is about 73 mm across. The assembled rinser extends 73 mm below the outlet.

## Printing without supports

**Use the supplied orientations.** Start with supports off and a 5 mm outside brim on the upright catcher. The brim anchors the small foot to the bed. Trim it flush before assembly. Use the same revision of the threaded socket, collar, catcher and rotor together. The revised rotor is shorter and its jets sit 3 mm lower on the shaft.

| Part | Face on the bed |
| --- | --- |
| Test socket | Wide flange |
| Screw collar | Small opening, threaded end up |
| TPU grip | Flat base, fingers up |
| Catcher | Shaft tip, large cup opening up |
| Rotor | End nearest the identification groove |
| Clip | Flat side |

The underside grows from the shaft at about 44° from vertical. Eight pointed arches carry the surface over the drains. The thread flanks climb more steeply, and each feed port and jet has a pointed roof over its round flow path. The peaks are intentional. Leave them intact when cleaning the passages.

![Print paths on the old and revised rinser plates](pull_down/print-comparison.png)

**Slicer check.** With automatic support generation enabled, PrusaSlicer 2.9.2 generated no support paths for any of the three new plates. The previous main plate used an estimated 80.62 cm³ of filament including supports. The revised main plate used 44.03 cm³ including the brim. Both used the same settings. These are slicer estimates. A physical print test is still needed.

- 0.4 mm nozzle, 1.75 mm filament, 0.45 mm extrusion width including external perimeters
- 0.20 mm first layer, 0.16 mm following layers, 4 perimeters, 15% infill, 5 mm outer brim
- Automatic overhang threshold (0 in PrusaSlicer), support generation on for the comparison, “Don’t support bridges” enabled

Check the layer preview for continuous paths up the taper and over the arches. Fixed angle thresholds can add unnecessary support around the taper. Keep support out of the threads, running surfaces, drains and water passages. If the arches droop, try a lower layer height and slower outer walls. If needed, paint support only under the affected exterior edges where it can be removed.

## Check the clamp before printing plate 3

1. **Check the head.** Measure the outside diameter of the lower rim. The lowest 14 mm should be round and clear of controls. The design assumes a straight wall or a gentle flare, up to 0.1 mm radius change per mm of height. The estimate for your head uses the 43 mm face and 26.5 mm neck about 88 mm apart. The neck is never clamped. Check that the aerator fits inside the 36.8 mm center opening and clears the 15 mm deep recess in the finished catcher.
2. **Print plates 1 and 2 separately.** Keep the collar's smaller opening on the bed. Print the TPU grip flat with fingers pointing up. Use dry TPU and a flexible filament profile. The fingers need to bend and spring back. A rigid print here can jam or damage the finish. Clean strings and rough edges from all slots and threads.
3. **Assemble the short socket with the water off.** Check that the collar threads on smoothly by hand, then remove it. Align the three tabs on the TPU base with the pockets in the socket, fingers up. Start the collar with its large threaded end down. Leave about a 5 mm gap between the bottom of the collar and the flange on the socket. This is the open reference position.
4. **Try the fit over an empty sink.** Center the socket over the outlet and seat the metal rim on the TPU ledge. Hold the socket and turn only the collar clockwise from above until gently snug. On the estimated 43 mm taper, first contact should occur around two-thirds of a turn from the open reference. The 4.8 mm pitch gives just over one turn of total travel. Stop at contact if it binds. Never force the collar against the flange or tighten with tools.
5. **Test and release.** Support both pieces. Check button clearance and try a light downward tug, first dry and then with the rim damp. Stop if it slips, touches the buttons, marks the finish or reaches the stop without gripping. Loosen counterclockwise until the fingers release, then pull straight down. Keep water off throughout the socket test.

## Assemble the rinser

- Print plate 3. Remove the brim and check the rotor bore and threads for strings. Check the four 4.2 mm feed ports and four 2.8 mm jets for any sagging strands across the openings.
- Clean all passages. Check each underside slot with a flexible probe. Pour water into the outer channel over the sink and confirm all eight drain. The optional `fit_gauge.stl` checks the rotor bore on the shaft.
- Transfer the TPU insert and collar from the short socket to the catcher. Slide the rotor over the shaft, identification groove toward the tip. Press the flat C-shaped clip in **sideways** into the narrow groove between the rotor and the bottom lip. It should snap fully around the shaft. Check that it resists a light pull and the rotor spins freely when wet. Replace a loose, stressed or cracked clip.
- Attach as in the socket test. Hold the fixed teal body below the collar. Keep hands clear of the spinning sleeve and underside drains. Always stop water before fitting, loosening or swapping parts. Remove the rinser before letting the head retract. Never leave it hanging unattended.

## Adjust the spray

**Lower the head before turning on water.** Your docked outlet sits 11.5 inches above the rim. Start with the metal face about 4 inches above it, a pull of roughly 7.5 inches. This puts the jets about 2 inches above the rim and the lowest point about 1.1 inches above it. Maintain the required local air gap above the flood rim and never submerge the device. Keep the head vertical. Use a splash shield and a gentle cold center stream for testing. Avoid the outer shower setting.

Raise the head slightly to hit higher or lower it within the air-gap limit to hit lower. Turn the water off to change angles. Slide the snap clip out sideways, swap the rotor and refit the clip. Check it is secure.

| Sleeve | Angles below horizontal | Use |
| --- | --- | --- |
| rotor_standard | 8° and 16° | Start here |
| rotor_steep | 14° and 22° | Reduce overspray on the close walls |
| rotor_reach | 4° and 10° | Try only if the close walls have plenty of splash margin |

A central bore feeds four radial ports and an uninterrupted circular gallery. All four jets point partly sideways to drive the rotor. Watch for four streams and mark a dot on the rotor to check rotation. If it sticks, check the seam, holes and snap clip for drag. A little leakage is expected. Stop if the cup overflows heavily, the attachment slips or spray leaves the sink. Never seal the bottom drains or pressurize the printed parts. Remove, clean and dry after use. Experimental cold rinse use only. Use a strainer for larger scraps.

### How far could the water travel?

Your 29.5 × 15 × 8.5 inch bowl has a near wall about 191 mm from center and end walls about 375 mm away. At a hypothetical 2 m/s exit speed the standard 8° pair would land about 16 mm below the near rim and 166 mm below the end rim. The 16° pair would land 45 mm below the near rim and reach the floor before the end wall. At 1.5 m/s even the flatter pair falls short of the end wall. At high speeds the reach rotor can clear the rim.

These are stationary-stream estimates using gravity. The center funnel lip sits about 37 mm above the feed ports. A 37 mm water column would yield only about 0.85 m/s before losses. Greater speed depends on capturing momentum from the faucet stream. Rotation, aeration, flow losses and tilt change the result. A full sweep from the center is uncertain. Move the head along the bowl to rinse each end if necessary, watching for splash.

## Build123d source

To install the locked environment without launching the viewer, run `uv sync --locked`. To regenerate the compact print files and run the tests, use

```sh
uv run pulldown.py
uv run plates.py
uv run python -m unittest -v test_pulldown
```

The screw, TPU fingers and snap clip are in `clamp.py`. `Fit` in `pulldown.py` holds the faucet and sink estimates. Selecting a different example diameter in the viewer changes the illustration only. The supplied parts adjust mechanically across the intended range. Changing the clamp geometry requires matching changes to the grip, threaded socket and cap.

The generator prints idealized trajectories for all three rotors. `plates.py` reads the STLs and verifies the 3MF meshes and positions after export. The checks cover nominal CAD clearances and passage geometry. They cannot predict the grip of printed TPU or the available water power. The PDF and illustrations show the supplied settings. The shared `sprayer.py` also contains an earlier standalone concept. Use `pulldown.py` for this clamp.
