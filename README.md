# Compact pull-down sink rinser

The **pull_down** folder is the current design. It adds 73 mm (2.87 inches) below the spray head and spans 76 mm across the strap tabs. The catcher, shaft and feed channels print in one piece. There is no added hose. This is a CAD-checked prototype. Fit, spin and rinsing performance still need a physical test.

![Assembled and separated views](pull_down/assembly.png)

## Interactive 3D view

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run this from the project root. The first run sets up Python 3.12 and installs the dependencies from `uv.lock` into `.venv`.

```sh
uv run pulldown.py --view
```

Drag to rotate, scroll to zoom and click a part in the legend to hide or show it. Double-click a name to isolate that part. The preview uses the current build123d geometry and leaves the print files alone.

Choose a different sleeve with `uv run pulldown.py --view --pattern steep` or `--pattern reach`. On a machine without a desktop, run `uv run pulldown.py --view --no-open` and open `pull_down/view-standard.html` on a computer with a WebGL-capable browser. The HTML works offline.

## Print in two stages

Open the 3MF files as geometry in your slicer, select your own printer and material, and keep the parts separate on the bed. Each plate fits a 180 × 180 mm bed. The individual STL files are alternatives. The STEP is an assembly reference. The illustration uses an estimated head profile based on the photos. The bronze faucet, straps, pads and screws are omitted from the STEP.

1. **dry_fit.3mf** includes two identical collar halves and a closed face gauge. With the tap **off**, slip the gauge over the lower rim. The Ø46 opening surrounds a nominal Ø43 face. Only the metal rim should rest on the ledge. Check that the center aerator and surrounding spray holes clear the Ø39 × 15 deep pocket. Never run water into this gauge.
2. Try the 7 mm high split collar around the Ø26.5 end of the removable head just below the docking seam and above the buttons. Allow space for soft liners inside the Ø29.5 bore. Orient the two strap tabs to either side of the buttons. The collar must clear the joint, buttons and moving hose. If it binds, stop and adjust the fit. Keep both halves for final assembly.
3. **rinser.3mf** contains the one-piece catcher, standard rotor and keeper. Use PETG at 100% scale, 0.4 mm nozzle, 0.16 mm layers, 4 walls and 10–15% infill as a starting point. Keep the catcher upright with the small O-ring end on the bed. Add a wide brim to the catcher and check adhesion. Inspect the sliced 4.2 mm side ports, 2.8 mm jets, 1.6 mm bearing shoulder and tab undersides. Use external support only where needed. Block support in the water passages, bearing surfaces and O-ring groove.
4. If needed, **fit_gauge.stl** checks the rotor running fit. The Ø20.36 bore should slide easily over both Ø20 bearing lands. Remove seam ridges, brim and stringing. Clear the ports and angled jets with a thin flexible probe and rinse away debris. Neither gauge belongs in the final assembly.

## Supply separately

- One 14 mm inside diameter × 2.5 mm cross-section silicone O-ring.
- Two stainless M3 × 22 mm screws with matching nuts. Lightly deburr the 3.6 mm holes.
- Two 10 mm wide double-sided hook-and-loop straps, about 270–300 mm long, trimmed after fitting. Use thin non-marring pads where the plastic touches the finish. Start with about 0.5–1 mm at the collar.

## Assemble with water off

1. Slide the rotor onto the bottom of the printed shaft. The thin identification groove faces down toward the shaft tip. Add the flat printed keeper and stretch the O-ring into the groove below it. Check the ring is seated, the keeper cannot fall off and the wet rotor spins freely. About 0.5 mm of axial movement is intentional.
2. Support the faucet head by hand. Fit the padded collar with screws across the two seams. Let the taper carry the load. Tighten gently, keeping the narrow band below the docking seam and above the upper button. Do not squeeze the housing or attach to the flexible hose.
3. Center the catcher under the outlet. Thread each strap through one catcher slot, around the outer tab, up through the corresponding collar slot and back around the outer edge to close the loop. Snug both equally. Keep the four overflow windows open. Check the straps and tabs by gently tugging over the empty sink. Confirm that the controls remain free.
4. Hold the head upright while rinsing. Do not let it retract or dock with the attachment fitted. Turn off the water and remove the device before letting the head retract.

## Adjust the spray

**Lower the head before turning on water.** Your docked outlet sits 11.5 inches above the rim. Start with the metal face about 4 inches above it, a pull of roughly 7.5 inches. This puts the jets about 2 inches above the rim and the lowest point about 1.1 inches above it. Maintain the required local air gap above the flood rim and never submerge the device. Keep the head vertical. Use a splash shield and a gentle cold center stream for testing. Avoid the outer shower setting.

Raise the head slightly to hit higher or lower it within the air-gap limit to hit lower. Turn the water off to change angles. Remove the O-ring and keeper, swap the rotor, then reinstall both.

| Sleeve | Angles below horizontal | Use |
| --- | --- | --- |
| rotor_standard | 8° and 16° | Start here |
| rotor_steep | 14° and 22° | Reduce overspray on the close walls |
| rotor_reach | 4° and 10° | Try only if the close walls have plenty of splash margin |

A central bore feeds four radial ports and an uninterrupted circular gallery. All four jets point partly sideways to drive the rotor. Watch for four streams and mark a dot on the rotor to check rotation. If it sticks, check the seam, holes and keeper for drag. A little leakage is expected. Stop if the cup overflows heavily, the attachment slips or spray leaves the sink. Never seal the overflow windows or pressurize the printed parts. Remove, clean and dry after use. Experimental cold rinse use only. Use a strainer for larger scraps.

### How far could the water travel?

Your 29.5 × 15 × 8.5 inch bowl has a near wall about 191 mm from center and end walls about 375 mm away. At a hypothetical 2 m/s exit speed the standard 8° pair would land about 13 mm below the near rim and 163 mm below the end rim. The 16° pair would land 42 mm below the near rim and reach the floor before the end wall. At 1.5 m/s even the flatter pair falls short of the end wall. At high speeds the reach rotor can clear the rim.

These are stationary-stream estimates using gravity. The vented cup has only about 50 mm of gravity head, equivalent to about 1 m/s before losses. Greater speed depends on capturing momentum from the faucet stream. Rotation, aeration, flow losses and tilt change the result. A full sweep from the center is uncertain. Move the head along the bowl to rinse each end if necessary, watching for splash.

## Build123d source

To install the locked environment without launching the viewer, run `uv sync --locked`. To regenerate the compact print files and run the tests, use

```sh
uv run pulldown.py
uv run plates.py
uv run python -m unittest -v
```

Edit Fit in pulldown.py for the face, neck, recess and bowl dimensions. The 83 mm collar center is an estimate for the assembly view. The straps determine the real spacing. The generator prints idealized trajectories for the three rotors. The 3MF exporter reads the resulting STL files. The PDF and illustration show the supplied settings. The shared sprayer.py also contains the initial standalone concept. Use pulldown.py for this compact build.
