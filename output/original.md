# Rotary sink rinser

A build123d prototype for rinsing loose debris down the walls of a sink. The head is 40 mm wide and 63 mm tall. A fixed spindle feeds a rotating sleeve through four radial ports and a circular channel. Four 2.1 mm jets point partly sideways to turn the sleeve by reaction. Opposing jets balance lateral forces. One pair aims 15° down from horizontal, the other 26°. Motion, reach, and splash have yet to be tested in water.

![Assembled head and exploded parts with illustrative water streams](assembly.png)

## Decide how to mount it

Use a compatible **commercial faucet outlet to 12 mm hose barb adapter**, its gasket, a short length of flexible 12 mm inside-diameter hose, and two correctly sized smooth-band clamps. Check faucet compatibility before buying. With a removable aerator, identify the thread diameter, pitch and which side is male. A pull-down or concealed outlet may need a manufacturer-specific fitting. Avoid clamping onto a tapered or decorative faucet. The printable end is designed for the hose. No faucet thread is assumed.

Keep the spindle vertical and near the center of the bowl. Measure the outlet height above the flood rim and subtract the adapter drop to the bottom of its barb. Allow for the exposed hose span between the two barb tips and 63 mm for the head. Add both barb insertion lengths to that span to obtain the hose cut length. Maintain the required plumbing air gap above the flood rim, even if the hose flexes. Never immerse the outlet. If you cannot maintain that gap or attach securely, use an isolated gravity-fed bench setup only.

## Print and fit

1. Start with the **spindle** and **fit_gauge** STLs as oriented. Use mm, 100% scale, PETG, a 0.4 mm nozzle, 0.16 mm layers and 5 walls as a starting point. Use solid infill on the spindle and keeper and 15–25% on the rotor to keep it light. Avoid supports in all passages. Check the sliced 4.2 mm bridges and the angled jets for obstructions.
2. Smooth the seam and any elephant foot. The gauge should slide freely on both 20 mm lands without much wobble. It checks diameter only. The default bore is 20.36 mm. Adjust the radial gap in small steps of 0.05 mm and reprint the gauge if necessary. Too much clearance wastes flow.
3. Print the **rotor** and **keeper**. Flush out filament fragments. Check all four jets with a thin flexible probe. Smooth the bearing faces, rinse off sanding residue, and make sure the sleeve spins freely when wet. Keep the gauge out of the assembly.
4. Slide the teal rotor over the hose end of the white spindle, **wider flat end down**. The 4 mm bevel faces the foot, the 5 mm bevel faces the hose. Add the gold keeper on the 16 mm upper shoulder. Stretch a purchased **14 mm ID × 2.5 mm cross-section silicone O-ring** over the tip into the small groove immediately above the keeper. It retains the washer. The running fit deliberately allows some leakage. Check the ring is fully seated and the rotor has about 0.4 mm of end play with the washer seated.
5. Slide the hose over both beads and clamp gently on the straight section below the beads, clear of the O-ring. Secure the other end to the adapter. Tug-test while dry. The STEP assembly includes the O-ring for reference.

## Test and tune

- Start with cold water from a vented gravity reservoir about 0.5–1 m above the head over a deep container. Secure the head, shield against splash and check for leaks through layer lines, slipping connections, blockage and free rotation. Watch for four separate jets and mark a spot on the rotor to see rotation.
- This is a removable experimental rinse tool. Printed parts have no pressure or drinking-water rating. Avoid direct mains pressure, hot water, blocked outlets and unattended use. A partially opened tap alone does not limit static pressure if blocked. Use a suitable low-pressure supply with pressure protection and backflow protection for faucet trials. Disconnect after use, clean, disassemble and dry. Collect large scraps in a strainer.
- If it sticks, check the seam, end play, bearing faces and holes first. If water mostly escapes at the ends, reduce the gap while maintaining free movement. If it spins but misses the wall, adjust height within the air-gap constraint or change both jet angles. Steeper jets hit lower. A round sweep in a rectangular bowl will hit the corners lower than the nearest walls.
- For a first estimate, the drop from a nozzle over a 200 mm horizontal run is about 54 mm at 15° and 98 mm at 26°, before gravity. Gravity increases the drop. Actual flow, rotation and the distance to each wall matter. Use a paper strip on each dry wall to map the wet band.

## Regenerate

From the repository root, use [uv](https://docs.astral.sh/uv/getting-started/installation/) to regenerate the original standalone design in `output/`.

```sh
uv run sprayer.py
uv run python -m unittest -v test_sprayer
```

Edit the defaults in `Design` to update the STLs and STEP. For a separate variation run

```sh
uv run python -c "from pathlib import Path; from sprayer import Design, export; export(Design(gap=0.23, shallow=20, steep=30), Path('trial'))"
```

Tests target the default output folder. They check the assembly, continuous feed, jet paths, STEP import and STL edges. The illustration and print guide show the original design and do not regenerate with the model.
