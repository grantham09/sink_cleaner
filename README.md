# Pull-down sink rinser

A screw collar grips the lower rim of a round faucet head. A small printed TPU seat fits over the central aerator and feeds four **2.8 mm jets** inside a rotating sleeve. The six parts print in PETG and TPU. No tubing, separate O-ring or metal fasteners are needed.

[Print guide](pull_down/print-guide.pdf) · [Parts checklist](pull_down/parts-list.pdf) · [CSV](pull_down/parts-list.csv) · [STEP assembly](pull_down/mount.step) · [Spray calculator](pull_down/jet-flow.html)

**Unrated prototype. Keep the faucet off for fitting.** The four jets are the only intended outlets. There is no pressure relief. The wet clamp can slip and a printed part can detach, even during brief use. Do not connect this prototype to live 40–50 psi plumbing. Test flow separately on a shielded, independently restrained rig with a limited gravity head and cold water. No physical print, pressure, retention or spin test has been performed.

![Fitted to the estimated faucet and exploded into six printed parts](pull_down/assembly.png)

## How it grips and spins

Turning the orange collar moves its internal taper down over 12 flexible fingers. The fingers press inward around the lower rim. On a flared head, they grip just above the widest part. The seal depends on holding the body up against the outlet while tightening. The collar supplies radial grip and does not pull the body up by itself. There is no positive latch on the faucet.

The red seat surrounds the central stream. The outer grip has gaps between its pads so it cannot serve as a second seal across the whole spray head. The shower ring stays outside the water path. The body has **no bottom drains or top vents**. Water passes down an 8.2 mm bore and through four 4.2 mm ports into a circular channel. This keeps each jet fed through a full turn. All four jets point partly sideways in the same direction, driving the sleeve the opposite way. The seat and the clearance around the moving sleeve can still leak.

![Section through the clamp, seat, feed bore and rotor](pull_down/cutaway.png)

## Print the clamp first

The collar measures 73 mm across. The assembled tool extends 73 mm below the metal face. It targets round rims 40–46 mm across with a straight side or gentle flare. The reference model uses a 43 mm face, a 26.5 mm neck and an estimated 88 mm taper. Only the bottom 14 mm needs to be clear of controls. Check the actual taper, outlet and finish before fitting.

| Plate | Material | Contents and print orientation |
| --- | --- | --- |
| 1 · [Dry fit](pull_down/dry_fit.3mf) | PETG | Short test socket with flange down, reusable collar with small opening down |
| 2 · [Grip and inlet](pull_down/liner_tpu.3mf) | Flexible TPU, start with 95A | Slotted grip with fingers up, small seat with wide foot down |
| 3 · [Rinser](pull_down/rinser.3mf) | PETG | Body with shaft tip down, standard rotor with groove end down, flat snap clip |

The test socket only checks the fit. Reuse the collar and both TPU parts on the final body. Use the files from this revision together. Individual STLs are in `pull_down/`. The plates fit a 180 × 180 mm bed. Select the printer and filament profiles in your slicer.

### Size the inlet seat

Measure the outside diameter of the **solid ring around the central mesh**, excluding the outer shower nozzles. Measure how far that ring sticks down past the metal face. The supplied seat assumes **18 mm across and 3 mm protrusion** from the photos. Its upper lip measures 14 mm inside and 16.4 mm outside. It stands 0.3 mm proud to allow for compression. The entire lip must touch a flat continuous surface and leave the mesh clear.

To make a seat for a different measurement, replace the two numbers below with diameter and projection in mm. The generator accepts 16–20 mm and 1.5–4.5 mm respectively.

```sh
uv run pulldown.py --seat 18 3
```

This writes only `pull_down/seat_custom.stl`. Substitute it for the stock seat in your slicer. The saved plates and viewers retain their defaults. To regenerate the whole model for your measurements, change `Fit.aerator` and `Fit.projection` in `pulldown.py`. If the surround is uneven, too narrow or obstructed, this inlet will need a different shape.

### Check the fit with the water off

1. Print plates 1 and 2. Trim brim and strings. Check that the collar screws smoothly onto the empty socket by hand, then remove it.
2. Press the seat into the center recess, **wide foot first**. Work the foot past the retaining lip all the way around. Align the three tabs on the grip with the socket pockets, fingers up. Start the collar with its threaded end down. Leave about 5 mm between the collar’s lower edge and the socket flange.
3. Support the head over an empty sink. Center the seat on the aerator and press up until the metal rim rests evenly on the TPU pads. Hold the socket still. Turn the collar clockwise as seen from above until just snug. The estimated 43 mm taper takes about two-thirds of a turn to reach contact. Total travel is 5 mm, just over one turn. Never force the stop or use tools.
4. Check button clearance and try a gentle downward tug while supporting both pieces. Repeat with the rim damp. Loosen counterclockwise and pull straight down. Inspect the seat contact all the way around. Stop if the clamp slips, marks the finish, interferes with controls, bottoms out or fails to seat. Passing this check does not establish pressure retention.

### Assemble the rotating end

1. Print plate 3. Trim the brim flush. Inspect the bore, all four ports and all four jets for stray strands. The pointed roofs above the round passages are intentional. Leave the tips intact.
2. The sleeve bore is 20.24 mm on a 20 mm shaft. This gives 0.12 mm radial clearance in CAD. The optional [bearing gauge](pull_down/fit_gauge.stl) checks this fit. Correct print seams or hole compensation if it binds. Increasing the gap increases leakage.
3. Slide the sleeve onto the shaft with the identification groove toward the tip. Press the C-shaped clip **sideways** into the shaft groove below the sleeve. Check that the clip is fully seated, resists a light pull and leaves the wet rotor free to turn. Discard any loose, stressed or cracked clip.
4. Transfer the seat, grip and collar to the body. Repeat the water-off fit check. Remove before the faucet retracts. Never leave the tool hanging on the head.

### Slicing without supports

Start with the supplied orientations and supports off. Use a 5 mm outer brim on the upright body. Check the layer preview for continuous walls and clear passages. The cone grows at about 44° from vertical. The threads and pointed roofs allow the channels to print without internal supports.

![PrusaSlicer toolpaths for the previous vented plate and current direct feed](pull_down/print-comparison.png)

PrusaSlicer 2.9.2 produced zero support paths on all three plates and the optional rotors with automatic supports enabled, threshold 0 and “Don’t support bridges” enabled. This check used a 0.4 mm nozzle, 0.45 mm line width including outer walls, a 0.20 mm first layer, 0.16 mm later layers, four perimeters, 15% infill and a 5 mm outer brim. Estimated volume including brims was 40.75 cm³ for the dry fit, 7.30 cm³ for the TPU and 40.09 cm³ for the rinser. Actual results depend on printer and material.

## Spray and adjustment

For controlled flow tests, fixture the **stationary body** behind a shield so the clamp cannot launch the assembly. Use a low-head gravity supply at the center inlet with the rotor free, never compressed air. Keep clear of the rotor. Stop flow before touching it. Check for four streams, free rotation, seepage and movement of the clip. Stop on any sign of binding, leakage at the seat, loosening or cracking. Drain, clean and dry all parts after testing.

Swap one printed sleeve at a time with the water off. Remove the clip sideways, swap the rotor, reinstall the clip and verify retention. All three sleeves use the same four 2.8 mm bores with pointed roofs.

| Sleeve | Downward pitches | Effect |
| --- | --- | --- |
| [Standard](pull_down/rotor_standard.stl) | 16° and 22° | Starting point for this sink |
| [Steep](pull_down/rotor_steep.stl) | 20° and 25° | More margin at close walls, less reach |
| [Reach](pull_down/rotor_reach.stl) | 8° and 16° | The flatter jets can clear the near rim |

Open [jet-flow.html](pull_down/jet-flow.html) locally in a browser to compare speeds and trajectories. The model centers the head vertically over a 29.5 × 15 × 8.5 inch sink. It assumes the face is about 4 inches above the rim, equivalent to pulling it down 7.5 inches from the 11.5 inch docked height. The lowest point is then only 28 mm above the rim. Maintain the required air gap and keep the assembly out of standing water. Raising the head raises the impact point. At docked height the jets can overshoot the sink.

| Assumed total through the jets | Speed relative to the nozzle | Near wall, 16° / 22° | End wall, 16° / 22° |
| --- | --- | --- | --- |
| 1.5 US GPM | 3.53 m/s | 26 / 51 mm below rim | 137 / 191 mm below rim |
| 2.0 US GPM | 4.71 m/s | 18 / 42 mm below rim | 104 / 154 mm below rim |

These examples use **600 RPM** to illustrate the effect of spin. At fixed flow, the moving outlet subtracts from the sideways jet velocity while sweeping around the bowl. The model includes gravity and the pointed roofs. It assumes equal flow through four open jets and ignores air drag, breakup and tilt. The 22° pair can hit the floor before reaching a corner. Actual flow through the jets, RPM and coverage require measurement.

The four openings total about 26.8 mm². At those assumed flows, the ideal stationary velocity head corresponds to about 0.9–1.6 psi before losses. That is neither a pressure rating nor an estimate of maximum internal pressure. The faucet’s supply pressure alone cannot predict the flow through this assembly.

## View or regenerate the CAD

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run from the project root. The first run sets up the locked Python 3.12 environment.

| Command | Result |
| --- | --- |
| `uv run pulldown.py --view` | OCP CAD Viewer with six selectable parts |
| `uv run pulldown.py --view ocp --no-open` | Send to a running OCP viewer or print a local URL |
| `uv run pulldown.py --view assembly` | Open the fitted and exploded assembly in a browser |
| `uv run pulldown.py --view assembly --no-open` | Save `pull_down/view-standard.html` for offline use |

OCP shows the parts in their relaxed positions. Hide the collar and use the Clip tab to inspect the seat and passages. OCP can use VS Code or start a local server, usually at `http://127.0.0.1:3939`. Leave the terminal running and press Ctrl+C to stop it.

The assembly viewer shows **Open**, **40 mm**, **43 mm**, **46 mm**, **Exploded** and **Below**. Click the legend to hide parts. The head, buttons and TPU flex are illustrative. Add `--pattern reach` or `--pattern steep` to either viewer command to preview other sleeves.

```sh
uv sync --locked
uv run pulldown.py
uv run plates.py
uv run python -m unittest -v test_pulldown
```

The first generator writes the STLs and STEP assembly and prints trajectory estimates. The plate generator validates the exported meshes and positions. The PDFs, images and browser calculator describe the supplied settings. The earlier standalone model in `sprayer.py` shares geometry helpers with this project. Use `pulldown.py` for the screw clamp.
