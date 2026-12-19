"""Printed screw-clamp faucet prototype. All dimensions in mm.

Face plane z=0, upward positive. The rotor uses its original local coordinates.
"""
import argparse
import os
import struct
import webbrowser
from dataclasses import dataclass
from math import atan, cos, sin, radians, sqrt, tan, hypot, pi
from pathlib import Path
from build123d import (
    Box, Color, Compound, Pos, Rot, export_step, export_stl,
)
from clamp import (
    CAM_GAP, collar, face_gauge, finger_travel, keyed_body,
    liner, retainer, seat, socket_profile, tighten,
)
from sprayer import ROOF_SLOPE, Design, turned, printable_bore, rotor, coupon

OUT = Path("pull_down")
PATTERNS = {"reach": (8, 16), "standard": (16, 22), "steep": (20, 25)}


@dataclass(frozen=True)
class Fit:
    face: float = 43
    taper: float = 0.09375  # estimated radius lost per mm above the rim
    aerator: float = 18  # estimated OD of the center outlet surround
    projection: float = 3  # estimated distance below the metal rim
    base: float = -66  # position of the bottom of the rotor relative to faucet face
    pull: float = 191  # hand-held displacement down from the dock
    height: float = 11.5*25.4
    width: float = 15*25.4
    length: float = 29.5*25.4
    depth: float = 8.5*25.4

    def __post_init__(self):
        if not (40 <= self.face <= 46 and 0 <= self.taper <= 0.1
                and 16 <= self.aerator <= 20 and 1.5 <= self.projection <= 4.5
                and self.base == -66):
            raise ValueError("Outside the design range for the printed clamp")


def catcher(f):
    """Continuous tapered shell with a direct feed to the rotor gallery."""
    feed = f.base + design().jet_z
    cup = turned([
        (0,-73), (8.9,-73), (9.4,-72.5), (9.4,-68.8),
        (7,-68.8), (7,-66), (10,-62.5),
        (10,feed-5.5), (7.5,feed-3), (7.5,feed+3), (10,feed+5.9),
        (10,-44.25), *socket_profile(), (4.1,feed-4), (0,feed-4),
    ])
    for x, y in [(1,0),(0,1)]:
        cup -= printable_bore((-12*x,-12*y,feed), (x,y,0), 4.2, 24)
    return keyed_body(cup)


def design(pattern="standard"):
    return Design(gap=0.12, jet_d=2.8, shallow=PATTERNS[pattern][0],
                  steep=PATTERNS[pattern][1], rotor_r=15.5)


def parts(f, pattern="standard"):
    """Unloaded assembly, with the printable shape of the flexible liner."""
    return dict(catcher=catcher(f), collar=collar(), liner=liner(),
                seat=seat(f.aerator, f.projection),
                rotor=Pos(Z=f.base)*rotor(design(pattern)),
                retainer=Pos(Z=f.base-2.8)*retainer())


def jet_speed(d, gpm):
    """Mean nozzle-relative speed for total US GPM *through* the four jets."""
    if gpm <= 0:
        raise ValueError("Jet flow must be positive")
    # Tangent roof replaces a circular segment with a triangle.
    area = 4*(d.jet_d/2)**2 * (pi + ROOF_SLOPE - atan(ROOF_SLOPE))
    return gpm*63.0901964/area


def launch(d, speed, pitch, rpm=0):
    """Outward, sideways and downward m/s in the sink frame, then bore drop in mm."""
    if speed <= 0 or rpm < 0:
        raise ValueError("Use positive jet speed and nonnegative reaction RPM")
    r, a, p = 10+d.gap, radians(d.skew), radians(pitch)
    # The nominal skew is measured at the inner mouth. The direction
    # relative to the local radius changes along the straight channel.
    offset = r*sin(a)
    chord = sqrt(d.rotor_r**2 - offset**2)
    horizontal = speed*cos(p)
    rim_speed = rpm*2*pi*d.rotor_r/60000
    return (horizontal*chord/d.rotor_r,
            horizontal*offset/d.rotor_r - rim_speed,
            speed*sin(p), (chord-r*cos(a))*tan(p))


def hit(f, d, speed, radius, pitch, rpm=0):
    """Depth below the rim in mm at a given distance from the rotor axis."""
    if radius <= d.rotor_r:
        raise ValueError("Target must be outside the rotor")
    outward, sideways, down, bore_drop = launch(d, speed, pitch, rpm)
    # Solve (r + outward*t)^2 + (sideways*t)^2 = radius^2 in the horizontal plane.
    span = radius**2 - d.rotor_r**2
    b = d.rotor_r*outward
    time = span / (sqrt(b*b + (outward**2 + sideways**2)*span) + b) / 1000
    drop = bore_drop + 1000*down*time + 4905*time**2
    return drop - (f.height - f.pull + f.base + d.jet_z)


def report(f):
    print("Illustrative jet flow and spin. Depth at side, end and corner in mm.")
    print("Negative is above the rim. Beyond", round(f.depth, 1), "mm hits the floor first.")
    for name in PATTERNS:
        d = design(name)
        for gpm in (1.5, 2.0):
            speed = jet_speed(d, gpm)
            for rpm in (0, 600):
                for p in (d.shallow, d.steep):
                    depths = [hit(f, d, speed, radius/2, p, rpm) for radius in
                              (f.width, f.length, hypot(f.width, f.length))]
                    print(f"{name} {gpm} GPM {rpm} RPM {p}°", [round(z,1) for z in depths])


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
    "catcher": ("Body and shaft", "#12868b"),
    "seat": ("TPU inlet seat", "#e66956"),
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


def example_head(f, face):
    """Estimated center outlet and outer shower ring, for fit illustrations."""
    a = f.aerator/2
    r = face/2
    return turned([(0,0),(a-2.5,0),(a-2.5,-f.projection),(a,-f.projection),
                   (a,0),(10.5,0),(10.5,-2),(14,-2),(14,0),
                   (r,0),(r-88*f.taper,88),(0,88)])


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
               "Exploded": dict(eye=dict(x=1.18,y=-2.1,z=0.68)), "Below": below}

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
            modes = {"Open", "Below"} if name in {"liner", "collar", "seat"} else set(choices)-{"Exploded"}
            add(name, shape, modes)
            lift = {"collar": 83, "liner": 40, "seat": 22, "rotor": -40, "retainer": -54}[name]
            add(name, Pos(Z=lift)*shape, {"Exploded"})
    add("seat", seat(f.aerator, f.projection, fitted=True), {"40 mm", "43 mm", "46 mm"})
    for face in (40,43,46):
        modes = {f"{face} mm"}
        r = face/2
        d = finger_travel(face, f.taper)
        add("liner", liner(d), modes)
        add("collar", tighten(assembly["collar"], d+CAM_GAP), modes)
        add("head", example_head(f, face), modes)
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seat", type=float, nargs=2, metavar=("OD", "PROJECTION"),
                      help="Export just a custom TPU seat for the measured center outlet (mm)")
    mode.add_argument("--view", nargs="?", const="auto", choices=("ocp", "assembly", "auto"),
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
    elif args.seat:
        try:
            insert = seat(*args.seat)
        except ValueError as exc:
            parser.error(str(exc))
        OUT.mkdir(parents=True, exist_ok=True)
        save_stl("seat_custom", insert, OUT)
    else:
        export()


if __name__ == '__main__':
    main()
