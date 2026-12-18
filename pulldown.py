"""Printed screw-clamp faucet prototype. All dimensions in mm.

Face plane z=0, upward positive. The rotor uses its original local coordinates.
"""
import argparse
import os
import struct
import webbrowser
from dataclasses import dataclass
from math import cos, sin, radians, sqrt, tan, hypot
from pathlib import Path
from build123d import (
    Axis, Box, Color, Compound, Plane, Polygon, Pos, Rot, export_step,
    export_stl, extrude, revolve,
)
from clamp import (
    CAM_GAP, DRAIN_RADIUS, collar, face_gauge, finger_travel, keyed_body,
    liner, retainer, socket_profile, tighten,
)
from sprayer import Design, turned, printable_bore, rotor, coupon

OUT = Path("pull_down")
PATTERNS = {"reach": (4, 10), "standard": (8, 16), "steep": (14, 22)}


@dataclass(frozen=True)
class Fit:
    face: float = 43
    taper: float = 0.09375  # estimated radius lost per mm above the rim
    recess: float = 15  # clearance depth for a protruding aerator
    base: float = -66  # position of the bottom of the rotor relative to faucet face
    pull: float = 191  # hand-held displacement down from the dock
    height: float = 11.5*25.4
    width: float = 15*25.4
    length: float = 29.5*25.4
    depth: float = 8.5*25.4

    def __post_init__(self):
        if not (40 <= self.face <= 46 and 0 <= self.taper <= 0.1
                and 12 <= self.recess <= 18 and self.base == -66):
            raise ValueError("Outside the design range for the printed clamp")


DRAIN_COUNT = 8
DRAIN_ANGLE = 34


def catcher(f):
    """Solid upper wall. The center funnel feeds the rotor. A ring of bottom
    openings around it lets backed-up water drain straight into the bowl.
    """
    inner, outer = 16.75, DRAIN_RADIUS
    # Grow the catcher from the shaft at 44 degrees from vertical. There
    # is no unsupported annular lip above the rotor. Keep the original
    # clamp datum, tip height and clip groove.
    feed = f.base + design().jet_z
    # Place the revolved seam between arches to avoid splitting an apex.
    cup = Rot(Z=180/DRAIN_COUNT)*turned([
        (0,-73), (8.9,-73), (9.4,-72.5), (9.4,-68.8),
        (7,-68.8), (7,-66), (10,-62.5),
        (10,feed-5.5), (7.5,feed-3), (7.5,feed+3), (10,feed+5.9),
        (10,-44.25), *socket_profile(), (outer,-f.recess),
        (14.25,-f.recess), (4.1,-f.recess-16), (4.1,feed-4), (0,feed-4),
    ])
    for x, y in [(1,0),(0,1)]:
        cup -= printable_bore((-12*x,-12*y,feed), (x,y,0), 4.2, 24)

    # Straight drains outside the rotor. Without arches the outer ends
    # would begin in mid-air as the cone widens beyond the drain radius.
    slot = revolve(Plane.XZ * Polygon(
        (inner,-40), (outer,-40), (outer,-10), (inner,-10), align=None),
        axis=Axis.Z, revolution_arc=DRAIN_ANGLE)
    # Cover the full chord of each slot. The roof grows inwards from both
    # edges of the adjacent ribs, ending well below the solid upper wall.
    half = outer*sin(radians(DRAIN_ANGLE/2)) + 0.3
    peak = -23.6
    spring = peak - 1.55*half
    roof = Plane.YZ * Polygon((-half,-40), (half,-40), (half,spring),
                              (0,peak), (-half,spring), align=None)
    # Rise outwards as well as sideways to limit the layer offset at the
    # intersection of the roof and cone.
    arch = Pos(X=18.5)*extrude(roof, amount=18, dir=(1,0,0.21))
    for i in range(DRAIN_COUNT):
        cup -= Rot(Z=i*360/DRAIN_COUNT-DRAIN_ANGLE/2)*slot
        cup -= Rot(Z=i*360/DRAIN_COUNT)*arch
    return keyed_body(cup)


def design(pattern="standard"):
    return Design(jet_d=2.8, shallow=PATTERNS[pattern][0],
                  steep=PATTERNS[pattern][1], rotor_r=15.5)


def parts(f, pattern="standard"):
    """Unloaded assembly, with the printable shape of the flexible liner."""
    return dict(catcher=catcher(f), collar=collar(), liner=liner(),
                rotor=Pos(Z=f.base)*rotor(design(pattern)),
                retainer=Pos(Z=f.base-2.8)*retainer())


def hit(f, d, speed, radius, pitch):
    """Depth below rim at the wall, stationary rotor, ideal ballistic stream."""
    r, a, p = 10+d.gap, radians(d.skew), radians(pitch)
    run = sqrt(radius**2 - (r*sin(a))**2) - r*cos(a)
    inside = sqrt(d.rotor_r**2 - (r*sin(a))**2) - r*cos(a)
    drop = run*tan(p) + 4905*((run-inside)/(1000*speed*cos(p)))**2
    return drop - (f.height - f.pull + f.base + d.jet_z)


def report(f):
    for name in PATTERNS:
        d = design(name)
        for speed in (1.5, 2, 2.5):
            print(name, speed, 'm/s. Estimated depths in mm at side, end and corner')
            for p in (d.shallow, d.steep):
                print(p, [round(hit(f, d, speed, radius/2, p)) for radius in
                          [f.width, f.length, hypot(f.width, f.length)]])


def save_stl(name, shape, folder):
    if not shape.is_valid or len(shape.solids()) != 1:
        raise ValueError(name)
    on_bed = Pos(Z=-shape.bounding_box().min.Z)*shape
    path = folder / (name + '.stl')
    if not export_stl(on_bed, path, tolerance=0.012, angular_tolerance=0.06):
        raise RuntimeError(name)
    # OCCT expands some bounding boxes by its 1e-7 mm modelling tolerance.
    # Snap the bed vertices to zero after rotation and binary STL conversion.
    data = bytearray(path.read_bytes())
    for start in range(84, len(data), 50):
        for offset in (start + 20, start + 32, start + 44):
            if abs(struct.unpack_from('<f', data, offset)[0]) < 1e-6:
                struct.pack_into('<f', data, offset, 0)
    path.write_bytes(data)
    print(name, round(shape.volume/1000, 2), 'cm³')


STYLES = {
    "catcher": ("Catcher", "#12868b"),
    "collar": ("Screw collar", "#f1a73c"),
    "liner": ("TPU collet", "#374d5b"),
    "rotor": ("Rotor", "#94c7df"),
    "retainer": ("Snap clip", "#f19345"),
    "head": ("Estimated faucet", "#bf8446"),
    "buttons": ("Button clearance", "#25303a"),
}


def export(f=Fit(), folder=OUT):
    folder.mkdir(exist_ok=True, parents=True)
    save_stl('fit_gauge', coupon(design()), folder)
    save_stl('face_gauge', face_gauge(), folder)
    assembly = []
    for name, shape in parts(f).items():
        # Print the collar with the small opening on the bed, thread accessible.
        if name != "rotor":
            save_stl(name, Rot(X=180)*shape if name == "collar" else shape, folder)
        solid = shape.solids()[0]
        solid.color, solid.label = Color(STYLES[name][1]), name
        assembly.append(solid)
    if not export_step(Compound(children=assembly, label="Printed clamp rinser"), folder/'mount.step'):
        raise RuntimeError('STEP export failed')
    for name in PATTERNS:
        save_stl('rotor_'+name, rotor(design(name)), folder)
    report(f)


def view(pattern="standard", open_browser=True, folder=OUT):
    """Preview different rim sizes. TPU deflection is illustrative only."""
    import plotly.graph_objects as go

    f = Fit()
    assembly = parts(f, pattern)
    fig = go.Figure()
    states = []
    front = dict(eye=dict(x=1.4, y=-1.95, z=1.15))
    above = dict(eye=dict(x=1.25, y=-1.5, z=1.8))
    below = dict(eye=dict(x=0.45, y=-1.15, z=-2.15))
    choices = {"Open": above, "40 mm": front, "43 mm": front, "46 mm": front,
               "Exploded": front, "Below": below}

    def add(name, shape, modes):
        label, color = STYLES[name]
        vertices, triangles = shape.tessellate(0.04, 0.16)
        x, y, z = zip(*(tuple(v) for v in vertices))
        i, j, k = zip(*triangles)
        states.append(modes)
        fig.add_mesh3d(x=x, y=y, z=z, i=i, j=j, k=k, color=color,
                       name=label, showlegend=True, hoverinfo="name",
                       visible="43 mm" in modes,
                       lighting=dict(ambient=0.55, diffuse=0.8, specular=0.2))

    for name, shape in assembly.items():
        if name == "catcher":
            add(name, shape, set(choices))
        else:
            modes = {"Open", "Below"} if name in {"liner", "collar"} else set(choices)-{"Exploded"}
            add(name, shape, modes)
            lift = {"collar": 59, "liner": 22, "rotor": -40, "retainer": -54}[name]
            add(name, Pos(Z=lift)*shape, {"Exploded"})
    for face in (40,43,46):
        modes = {f"{face} mm"}
        r = face/2
        d = finger_travel(face, f.taper)
        add("liner", liner(d), modes)
        add("collar", tighten(assembly["collar"], d+CAM_GAP), modes)
        add("head", turned([(0,-5),(12,-5),(12,0),(r,0),(r-88*f.taper,88),(0,88)]), modes)
        add("buttons", Pos(r-2,0,47)*Box(6,12,58), modes)

    controls = [dict(label=label, method="update", args=[
        dict(visible=[label in modes for modes in states]), {"scene.camera": camera}])
        for label, camera in choices.items()]
    axis = dict(visible=False)
    fig.update_layout(
        title=f"Pull-down rinser · {pattern} rotor",
        scene=dict(aspectmode="data", xaxis=axis, yaxis=axis, zaxis=axis,
                   camera=front),
        updatemenus=[dict(type="buttons", buttons=controls, direction="right", active=2,
                          x=0, xanchor="left", y=1.00, yanchor="top")],
        legend=dict(title_text="Click to hide or show"),
        margin=dict(l=0, r=10, t=66, b=0),
        paper_bgcolor="#f3f7f8",
    )
    folder.mkdir(parents=True, exist_ok=True)
    path = (folder / f"view-{pattern}.html").resolve()
    fig.write_html(path, include_plotlyjs=True, config={"displaylogo": False})
    print(f"Interactive model saved to {path}")
    if open_browser:
        try:
            webbrowser.get()
        except webbrowser.Error:
            print("Open the saved HTML file in a WebGL-capable browser.")
        else:
            fig.show(renderer="browser", config={"displaylogo": False})
    return path


def view_ocp(pattern="standard", open_browser=True):
    """Send separate printable solids to OCP, starting a local viewer if needed."""
    from ocp_vscode import Camera, get_port, set_port, show
    from ocp_vscode.comms import port_check

    model = parts(Fit(), pattern)
    names, colors = zip(*(STYLES[n] for n in model))

    def display():
        show(*model.values(), names=list(names), colors=list(colors),
             axes=False, reset_camera=Camera.RESET)

    # Only look up the editor registry if present. OCP otherwise tries to
    # create a lockfile even in a read-only home directory.
    port = get_port() if (Path.home()/".ocpvscode").exists() or os.getenv("OCP_PORT") else None
    port = port or 3939
    set_port(port)
    if port_check(port):
        display()
        return

    from ocp_viewer.server import create_server
    from threading import Thread
    from time import sleep

    viewer, server = create_server({"host": "127.0.0.1", "port": port})
    url = f"http://{viewer.host}:{viewer.port}"
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        print(f"OCP CAD Viewer at {url}  (Ctrl+C to stop)", flush=True)
        if open_browser:
            webbrowser.open(url)
        # The server relays models to a live browser. Send on first connection
        # and on refresh so a late WebGL startup never loses the assembly.
        last_browser = None
        while worker.is_alive():
            browser = viewer.browser
            if browser is not None and browser is not last_browser:
                display()
                last_browser = browser
            sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        if viewer.browser is not None:
            viewer.browser.close()


def main():
    parser = argparse.ArgumentParser(description="Export the compact rinser or inspect it in 3D.")
    parser.add_argument("--view", nargs="?", const="auto", choices=("ocp", "assembly", "auto"),
                        help="Inspect the CAD in OCP (default) or open the offline assembly viewer")
    parser.add_argument("--pattern", choices=PATTERNS, help="Rotor to preview (default: standard)")
    parser.add_argument("--no-open", action="store_true",
                        help="Save assembly HTML without opening it, or serve OCP with --view ocp.")
    args = parser.parse_args()
    if args.view:
        # Preserve the original noninteractive HTML export command.
        html = args.view == "assembly" or (args.view == "auto" and args.no_open)
        preview = view if html else view_ocp
        preview(args.pattern or "standard", not args.no_open)
    elif args.no_open or args.pattern:
        parser.error("--no-open and --pattern require --view")
    else:
        export()


if __name__ == '__main__':
    main()
