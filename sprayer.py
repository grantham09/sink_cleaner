"""Reaction-driven sink rinser. Lengths in mm. Z=0 is the lower bearing face."""
from dataclasses import dataclass
from math import cos, sin, radians, sqrt
from pathlib import Path

from build123d import (
    Axis, Color, Compound, Plane, Polygon, Pos, Solid, Torus,
    export_step, export_stl, revolve,
)


@dataclass(frozen=True)
class Design:
    gap: float = 0.18  # running clearance per side, after finishing
    jet_d: float = 2.1
    shallow: float = 15  # depression below horizontal
    steep: float = 26
    skew: float = 48  # from outward radius at the inner mouth
    hose_id: float = 12
    rotor_r: float = 20

    def __post_init__(self):
        if not (0.08 <= self.gap <= 0.4 and 1.6 <= self.jet_d <= 2.8 and self.rotor_r in (15.5, 20)
                and 0 < self.shallow <= self.steep <= 32
                and 25 <= self.skew <= 52 and 12 <= self.hose_id <= 13):
            raise ValueError("Outside the supported geometry range")


def turned(points):
    """Revolve a section specified as (radius, elevation) pairs."""
    return revolve(Plane.XZ * Polygon(*points, align=None), axis=Axis.Z)


def drill(start, direction, diameter, length):
    return Solid.make_cylinder(diameter / 2, length, Plane(origin=start, z_dir=direction))


def spindle(d):
    h = d.hose_id / 2
    # Flat foot, two bearing lands, annular feed, keeper seat, O-ring groove,
    # then two hose beads. The axial bore has a closed bottom.
    part = turned([
        (0, -3), (12.5, -3), (13, -2.5), (13, -0.4), (12.6, 0),
        (10, 0), (10, 11.5), (7.5, 14), (7.5, 20), (10, 22.5),
        (10, 32.1), (9.7, 32.4), (8, 32.4), (8, 34.6),
        (7, 34.6), (7, 37.3), (8, 38.3), (8, 39), (h, 41),
        (h, 51), (h+0.7, 51.7), (h, 55), (h+0.7, 55.7),
        (h-0.3, 60), (4.6, 60), (4.1, 59.5), (4.1, 13), (0, 13)
    ])
    for x, y in [(1, 0), (0, 1)]:
        part -= drill((-12*x, -12*y, 17), (x, y, 0), 4.2, 24)
    return part


def jets(d):
    """Return inner mouth, unit outward direction and distance to outer wall."""
    r = 10 + d.gap
    a = radians(d.skew)
    run = sqrt(d.rotor_r**2 - (r*sin(a))**2) - r*cos(a)
    for i, pitch in enumerate([d.shallow, d.steep]*2):
        theta, p = radians(i*90), radians(pitch)
        origin = (r*cos(theta), r*sin(theta), 17)
        v = (cos(theta+a)*cos(p), sin(theta+a)*cos(p), -sin(p))
        yield origin, v, run/cos(p)


def rotor(d):
    r = 10 + d.gap
    part = turned([
        (r+0.4, 0), (16, 0), (20, 4), (20, 27), (15, 32),
        (r+0.4, 32), (r, 31.6), (r, 0.4)
    ] if d.rotor_r == 20 else [
        (r+0.4, 0), (12.6, 0), (12.6, 2.5), (12, 3.1), (12, 4), (12.6, 4.6),
        (12.6, 8), (15.5, 10.9), (15.5, 20),
        (12.6, 22.9), (12.6, 32), (r+0.4, 32), (r, 31.6), (r, 0.4)
    ])
    for origin, v, length in jets(d):
        start = tuple(o-4*u for o, u in zip(origin, v))
        part -= drill(start, v, d.jet_d, length+8)
    return part


def keeper():
    return turned([(8.45, 0), (12.7, 0), (13, 0.3), (13, 1.7),
                   (12.7, 2), (8.45, 2), (8.15, 1.7), (8.15, 0.3)])


def coupon(d):
    r = 10 + d.gap
    return turned([(r+0.4, 0), (13, 0), (13, 5), (r, 5), (r, 0.4)])


def model(d):
    parts = [spindle(d), rotor(d), Pos(Z=32.4)*keeper(), Pos(Z=35.85)*Torus(8.25, 1.25)]
    solids = []
    for part, name, color in zip(parts, ['spindle', 'rotor', 'keeper', 'purchased_O_ring'],
                                 ['#e2e5dc', '#07878c', '#efac43', '#293039']):
        if not part.is_valid or len(part.solids()) != 1:
            raise ValueError(f"Invalid part: {name}")
        solid = part.solids()[0]
        solid.label, solid.color = name, Color(color)
        solids.append(solid)
    return solids


def export(d=Design(), folder=Path('output')):
    folder.mkdir(exist_ok=True, parents=True)
    parts = model(d)
    gauge = coupon(d)
    gauge.label = 'fit_gauge'
    for part in [*parts[:3], gauge]:
        on_bed = Pos(Z=-part.bounding_box().min.Z) * part
        if not export_stl(on_bed, folder/f'{part.label}.stl', tolerance=0.012,
                          angular_tolerance=0.06):
            raise RuntimeError(part.label)
        print(f'{part.label}: {part.volume/1000:.1f} cm³')
    if not export_step(Compound(children=parts, label="Rinser"), folder/'rinser.step'):
        raise RuntimeError("STEP export failed")


if __name__ == '__main__':
    export()
