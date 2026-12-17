# Compact pull-down sink rinser

With the water off, hold the pull-down head in one hand and push the assembled rinser onto the **43 mm outlet** with the other. A soft O-ring grips the taper. To remove it, hold the head steady, twist the wide lip slightly and pull straight down. Both rings stay in the rinser. Nothing stays on the faucet.

The **pull_down** folder contains the current push-on design. It covers only the lowest 11.5 mm of the head, spans 59.4 mm and extends 73 mm below the outlet. The two buttons and docking joint should stay clear. This is a friction fit. Support the body while using it. Real grip, rotation and spray reach still need bench testing.

![Assembled and separated views](pull_down/assembly.png)

## Interactive 3D view

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run this from the project root. The first run sets up Python 3.12 and installs the dependencies from `uv.lock` into `.venv`.

```sh
uv run pulldown.py --view
```

Drag to rotate, scroll to zoom and click a part in the legend to hide or show it. Double-click a name to isolate that part. The preview uses the current build123d geometry and leaves the print files alone.

Choose a different sleeve with `uv run pulldown.py --view --pattern steep` or `--pattern reach`. On a machine without a desktop, run `uv run pulldown.py --view --no-open` and open `pull_down/view-standard.html` on a computer with a WebGL-capable browser. The HTML works offline.

## What to print and buy

- Start with **[dry_fit.3mf](pull_down/dry_fit.3mf)** or **[face_gauge.stl](pull_down/face_gauge.stl)**. This open test socket reproduces the exact lip, groove and ledge in a 13.5 mm high print. It checks grip and release only.
- Buy a soft **38 mm ID × 4 mm cross-section** silicone O-ring for the push-on grip. About 40–50 Shore A is a starting point. ID means inside diameter. Use a **14 mm ID × 2.5 mm cross-section** O-ring for the rotor. These are the only two purchased parts.
- Once the socket fits, print **[rinser.3mf](pull_down/rinser.3mf)**. It contains the vented catcher, standard rotor and keeper. The O-rings in the STEP file and viewer are reference geometry. The illustration shows an estimated faucet profile. No collar, screws, straps or additional hose are needed.

## Check the socket first

1. With the tap off, check the empty test socket for rough edges and clean off grit. The plastic should clear the head without scraping. Only the flat outer metal rim should bear on the ledge. Check for 12 mm of smooth body below the lowest button.
2. Pinch the large O-ring into an oval and tuck it into the internal groove from above. Run a finger around the ring to seat it evenly. The lip retains the ring while the groove gives it room to expand over the flared end.
3. Over an empty sink, press the socket onto the outlet. Try removing it by the wide lip with a slight twist. Repeat with the rim damp and the tap still off. Check that the ring stays in the groove, the socket resists a light straight pull and you can remove it without tools. Stop if it slips, binds or marks the finish. Avoid lubricant and never pry against the faucet.
4. A loose fit may indicate an undersized or unusually steep taper. If the rigid opening binds, measure the widest point with calipers. Change `Fit.face` to the actual diameter in mm (supported range 42–44) and repeat the socket test. Do not force a mismatched part. The rigid model checks clearance, not friction or elasticity.

## Print and assemble once

Open either 3MF as geometry and use your own printer profile. Both plates fit a 180 × 180 mm bed. Start with PETG at 100% scale, a 0.4 mm nozzle, 0.16 mm layers, 4 walls and 10–15% infill. Keep the catcher upright with the small O-ring end on the bed. Add a wide brim. Inspect the sliced grip groove, 4.2 mm feed ports and 2.8 mm jets. Keep supports out of the grooves, water passages and bearing surfaces.

1. Clear strings and debris. Smooth the seam and any sharp edges around the socket and bearing. Rinse the parts clean. The optional **fit_gauge.stl** checks the Ø20.36 rotor bore against the Ø20 shaft. Leave both test pieces out of the final assembly.
2. Transfer the large ring from the test socket to the groove inside the wide end of the catcher. Check that the central aerator and spray holes fit inside the Ø39 × 15 mm pocket without touching. The six downward overflow holes must remain open.
3. Slide the rotor over the small shaft, thin identification groove toward the tip. Add the flat keeper, then stretch the small O-ring into the groove below the keeper. Check for free rotation when wet and about 0.5 mm of end play.

## Daily use

**Attach** with the water off by pushing the wide end over the rim. Check that the assembled weight does not make it slip. Keep a hand on the wide body, clear of the vents and spinning rotor. This prototype has no positive latch. Do not leave it hanging unattended.

**Detach** with the water off. Support the spray head, gently twist and pull the wide lip down. Do not pull on the rotor or twist the faucet hose. Remove before letting the head retract. Check that both rings are seated, rinse and dry.

## Adjust the spray

**Lower the head before turning on water.** Your docked outlet sits 11.5 inches above the rim. Start with the metal face about 4 inches above it, a pull of roughly 7.5 inches. This puts the jets about 2 inches above the rim and the lowest point about 1.1 inches above it. Maintain the required local air gap above the flood rim and never submerge the device. Keep the head vertical. Use a splash shield and a gentle cold center stream for testing. Avoid the outer shower setting.

Raise the head slightly to hit higher or lower it within the air-gap limit to hit lower. Turn the water off to change angles. Remove the small O-ring and keeper, swap the rotor, then reinstall both.

| Sleeve | Angles below horizontal | Use |
| --- | --- | --- |
| rotor_standard | 8° and 16° | Start here |
| rotor_steep | 14° and 22° | Reduce overspray on the close walls |
| rotor_reach | 4° and 10° | Try only if the close walls have plenty of splash margin |

A central bore feeds four radial ports and an uninterrupted circular gallery. All four jets point partly sideways to drive the rotor. Watch for four streams and mark a dot on the rotor to check rotation. If it sticks, check the seam, holes and keeper for drag. A little leakage is expected. Stop if the cup overflows heavily, the attachment slips or spray leaves the sink. Never seal the overflow holes or pressurize the printed parts. Remove, clean and dry after use. Experimental cold rinse use only. Use a strainer for larger scraps.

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

Edit `Fit` in `pulldown.py` for the outlet diameter, recess and bowl dimensions. The generator prints idealized trajectories for the three rotors. The 3MF exporter reads the resulting STL files. The PDF and illustration show the supplied settings. The shared sprayer.py also contains the initial standalone concept. Use pulldown.py for this compact build.
