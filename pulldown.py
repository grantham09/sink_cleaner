"""Wrap-around pull-down faucet prototype. All dimensions in mm.

Face plane z=0, upward positive. The rotor uses its original local coordinates.
"""
import argparse
import webbrowser
from dataclasses import dataclass
from math import cos, sin, radians, sqrt, tan, hypot
from pathlib import Path
from build123d import Box, Compound, Color, Pos, Rot, Torus, export_step, export_stl
from sprayer import Design, turned, drill, model, coupon, keeper

OUT = Path("pull_down")
PATTERNS = {"reach": (4, 10), "standard": (8, 16), "steep": (14, 22)}


@dataclass(frozen=True)
class Fit:
    face: float = 43
    neck: float = 26.5
    recess: float = 15  # clearance depth for a protruding aerator
    neck_height: float = 83  # layout only, straps set this on the real head
    base: float = -66  # position of the bottom of the rotor relative to faucet face
    pull: float = 191  # hand-held displacement down from the dock
    height: float = 11.5*25.4
    width: float = 15*25.4
    length: float = 29.5*25.4
    depth: float = 8.5*25.4

    def __post_init__(self):
        if not (41 <= self.face <= 45 and 25 <= self.neck <= 28
                and 12 <= self.recess <= 18 and self.base == -66 and self.neck_height >= 30):
            raise ValueError("Check mount dimensions before going outside the design range")

def collar_half(f):
    """Identical halves mate at y=±0.5. Two M3 screws cross the seam."""
    half = Pos(0, 18.75, 3.5)*Box(19, 35.5, 7)
    half += Pos(0, 4.5, 3.5)*Box(53, 8, 7)
    half += turned([(1, 0), (20, 0), (20, 7), (1, 7)]) & (Pos(0, 11, 3.5)*Box(44, 21, 12))
    half -= drill((0, 0, -1), (0, 0, 1), f.neck+3, 12)
    half -= Pos(0, 31, 3.5)*Box(12, 4, 14)
    for x in [-22, 22]:
        half -= drill((x, -1, 3.5), (0, 1, 0), 3.6, 12)
    return half


def catcher(f):
    """One print, with integral bearing, axial feed, annular gallery and four ports."""
    lip = f.face/2 + 1.5
    seat = f.face/2 - 2
    # Print with the O-ring end on the bed. Keep the feed blind below the ports.
    cup = turned([(0,-73), (7.6,-73), (8,-72.6), (8,-70.8),
                  (7,-70.8), (7,-68.1), (8,-67.1), (8,-66), (10,-64),
                  (10,-54.5), (7.5,-52), (7.5,-46), (10,-43.5),
                  (10,-33.6), (11.6,-33.6), (lip+3, -33.6+lip+3-11.6),
                  (lip+3,8), (0,8)])
    wings = turned([(0, -36), (6, -36), (38, -4), (38, 6), (0, 6)])
    cup += wings & Box(18, 80, 90)
    cup -= turned([(0,-53), (4.1,-53), (4.1,-f.recess-16), (seat,-f.recess),
                   (seat,0), (lip,0), (lip,10), (0,10)])
    for x, y in [(1,0),(0,1)]:
        cup -= drill((-12*x,-12*y,-49), (x,y,0), 4.2, 24)
    for sign in [-1, 1]:
        cup -= Pos(0, sign*31, 0)*Box(12, 4, 40)
    # Break through the seat so that the interface cannot be sealed by a flat face.
    for angle in [45, 135, 225, 315]:
        cup -= Rot(Z=angle)*Pos(23, 0, -2)*Box(22, 10, 24)
    return cup


def face_gauge(f):
    # The floor detects overlong aerators. Never use this closed gauge wet.
    lip = f.face/2 + 1.5
    seat = f.face/2 - 2
    return turned([(0, -f.recess-1.2), (seat+1.6, -f.recess-1.2),
                   (seat+1.6, -5), (lip+1.6, -1.5), (lip+1.6, 8),
                   (lip, 8), (lip, 0), (seat, 0), (seat, -f.recess),
                   (0, -f.recess)])


def design(pattern="standard"):
    return Design(jet_d=2.8, shallow=PATTERNS[pattern][0],
                  steep=PATTERNS[pattern][1], rotor_r=15.5)


def parts(f, pattern="standard"):
    sleeve = model(design(pattern))[1]
    collar = Pos(Z=f.neck_height-3.5)*collar_half(f)
    return dict(catcher=catcher(f), collar_half=collar, other_half=Rot(Z=180)*collar,
                rotor=Pos(Z=f.base)*sleeve,
                keeper=Pos(Z=f.base-2)*keeper(), ring=Pos(Z=f.base-3.35)*Torus(8.25,1.25))


def hit(f, d, speed, radius, pitch):
    """Depth below rim at the wall, stationary rotor, ideal ballistic stream."""
    r, a, p = 10+d.gap, radians(d.skew), radians(pitch)
    run = sqrt(radius**2 - (r*sin(a))**2) - r*cos(a)
    inside = sqrt(d.rotor_r**2 - (r*sin(a))**2) - r*cos(a)
    drop = run*tan(p) + 4905*((run-inside)/(1000*speed*cos(p)))**2
    return drop - (f.height - f.pull + f.base + 17)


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
    if not export_stl(on_bed, folder/(name+'.stl'), tolerance=0.012, angular_tolerance=0.06):
        raise RuntimeError(name)
    print(name, round(shape.volume/1000, 2), 'cm³')


def export(f=Fit(), folder=OUT):
    folder.mkdir(exist_ok=True, parents=True)
    save_stl('fit_gauge', coupon(design()), folder)
    save_stl('face_gauge', face_gauge(f), folder)
    assembly = []
    for (name, shape), color in zip(parts(f).items(),
            ['#0c8b90', '#ffb047', '#ffb047', '#0c8b90', '#ffb047', '#333333']):
        if name not in ('ring', 'other_half', 'rotor'):
            save_stl(name, keeper() if name == "keeper" else shape, folder)
        solid = shape.solids()[0]
        solid.color, solid.label = Color(color), name
        assembly.append(solid)
    if not export_step(Compound(children=assembly, label='Pull down rinser'), folder/'mount.step'):
        raise RuntimeError('STEP export failed')
    for name in PATTERNS:
        save_stl('rotor_'+name, model(design(name))[1], folder)
    report(f)


def view(pattern="standard", open_browser=True, folder=OUT):
    """Render fresh CAD geometry without overwriting the printable files."""
    import plotly.graph_objects as go

    styles = {
        "catcher": ("Catcher", "#12868b"),
        "collar_half": ("Collar A", "#f1a73c"),
        "other_half": ("Collar B", "#f1a73c"),
        "rotor": ("Rotor", "#94c7df"),
        "keeper": ("Keeper", "#f1a73c"),
        "ring": ("O-ring", "#303a43"),
    }
    fig = go.Figure()
    for key, shape in parts(Fit(), pattern).items():
        label, color = styles[key]
        vertices, triangles = shape.tessellate(0.03, 0.12)
        x, y, z = zip(*(tuple(v) for v in vertices))
        i, j, k = zip(*triangles)
        fig.add_mesh3d(x=x, y=y, z=z, i=i, j=j, k=k, color=color,
                       name=label, showlegend=True, hoverinfo="name",
                       lighting=dict(ambient=0.5, diffuse=0.8, specular=0.2))

    axis = dict(visible=False)
    fig.update_layout(
        title=f"Pull-down rinser · {pattern} rotor",
        scene=dict(aspectmode="data", xaxis=axis, yaxis=axis, zaxis=axis,
                   camera=dict(eye=dict(x=2.7, y=-1.8, z=1.08))),
        legend=dict(title_text="Click to hide or show"),
        margin=dict(l=0, r=10, t=58, b=0),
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


def main():
    parser = argparse.ArgumentParser(description="Export the compact rinser or inspect it in 3D.")
    parser.add_argument("--view", action="store_true", help="Open an interactive browser preview")
    parser.add_argument("--pattern", choices=PATTERNS, help="Rotor to preview (default: standard)")
    parser.add_argument("--no-open", action="store_true", help="Save the preview without opening a browser")
    args = parser.parse_args()
    if args.view:
        view(args.pattern or "standard", not args.no_open)
    elif args.no_open or args.pattern:
        parser.error("--no-open and --pattern require --view")
    else:
        export()


if __name__ == '__main__':
    main()
