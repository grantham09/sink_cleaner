"""Printed clamp and thrust clip. Axial dimensions in mm from the faucet face."""

from build123d import Axis, Helix, Plane, Polygon, Pos, Rot, extrude, revolve, sweep

from sprayer import drill, turned

PITCH = 4.8
TRAVEL = 5.0
CAM_GAP = 0.4
OPEN_RADIUS = 23.7
CONTACT_HEIGHT = 5.3
FINGERS = 12
FINGER_ARC = 22
DRAIN_RADIUS = 20.35
FLOOR = -4.3


def thread(cutter=False):
    """Right-hand trapezoidal thread. Use the same helical phase on both parts.

    Extend the cutter through the nut entrance, ending just below its cone.
    A 0.35 mm radial allowance separates the crests from the opposing roots.
    """
    if cutter:
        z, height, root, crest, half = -20.7, 22.1, 31.79, 33.25, 0.50
    else:
        z, height, root, crest, half = -15.9, 11.35, 31.27, 32.90, 0.40
    # Both thread flanks climb 1.16 mm per mm of radial projection.
    # Keep the sweep clear of the next turn, even at the cutter's root.
    foot = half + 1.16*(crest - root)
    assert 2*foot < PITCH
    section = Plane.XZ * Polygon(
        (root, z-foot), (crest, z-half), (crest, z+half), (root, z+foot), align=None)
    path = Helix(PITCH, height, root, center=(0, 0, z))
    return sweep(section, path, is_frenet=True)


def socket_profile():
    """Shared seating recess and collar travel stop on the cup and test piece."""
    return [(34.5,-19), (34.5,-18), (31.5,-18), (31.5,-2.5),
            (31,-2), (28.15,-2), (28.15,FLOOR), (DRAIN_RADIUS,FLOOR)]


def keyed_body(body):
    # Three shallow pockets prevent the flexible liner turning with the collar.
    for a in (0, 120, 240):
        body -= Rot(Z=a)*drill((27.25,0,FLOOR), (0,0,1), 4.2, 4)
    return body + thread()


def face_gauge():
    """Use the production socket without the funnel to check fit and threading."""
    return keyed_body(turned([*socket_profile(), (DRAIN_RADIUS,-19)]))


def collar():
    """Female thread and 45 degree cone. The narrow end prints on the bed."""
    nut = turned([(32.9,-13), (35.9,-13), (36.5,-12.4), (36.5,12.8),
                  (35.9,13.4), (24.4,13.4), (23.9,12.9), (23.9,11.5),
                  (31.85,3.55), (31.85,-11.95)])
    for a in range(0, 360, 20):
        nut -= Rot(Z=a)*drill((37.4,0,-14), (0,0,1), 2, 30)
    return nut - thread(cutter=True)


def tighten(nut, travel):
    if not 0 <= travel <= TRAVEL:
        raise ValueError("Collar must stay between the open position and the lower stop")
    return Pos(Z=-travel)*Rot(Z=-360*travel/PITCH)*nut


def finger_travel(face, taper):
    """First contact estimate. Taper is radius lost per mm of height."""
    travel = OPEN_RADIUS - (face/2 - taper*CONTACT_HEIGHT)
    if not 0 <= travel <= TRAVEL-CAM_GAP:
        raise ValueError("Grip diameter outside the available cone travel")
    return travel


def liner(displacement=0):
    """TPU collet. Only the relaxed state (zero) is a printable part.

    For the viewer the tips follow the cone, conserving their nominal arc
    length. The simplified bent shape does not predict material response.
    """
    if not 0 <= displacement <= TRAVEL-CAM_GAP:
        raise ValueError("Outside the finger travel")
    base = turned([(18.4,FLOOR), (27.65,FLOOR), (27.65,-2.2), (23.5,-2.2),
                   (23.5,0), (18.4,0)])
    for a in (0, 120, 240):
        base += Rot(Z=a)*drill((27.25,0,FLOOR), (0,0,1), 3.4, 2.1)
    d = displacement
    profile = [(26.05,-2.2), (27.65,-2.2), (27.65-0.60*d,2.8),
               (28.5-d,5.3), (28.5-d,6.5), (27.65-d,7.35),
               (24.55-d,7.35), (OPEN_RADIUS-d,6.5), (OPEN_RADIUS-d,5.3),
               (26.05-0.60*d,2.8)]
    arc = FINGER_ARC * OPEN_RADIUS / (OPEN_RADIUS-d)
    petal = revolve(Plane.XZ * Polygon(*profile, align=None), axis=Axis.Z,
                    revolution_arc=arc)
    return base.fuse(*(Rot(Z=(i+0.5)*360/FINGERS-arc/2)*petal for i in range(FINGERS)))


def retainer():
    """Flat PETG snap clip with flared entry and integral rotor thrust face."""
    disk = turned([(7.2,0), (12.45,0), (12.7,0.25), (12.7,2.15),
                   (12.45,2.4), (7.2,2.4)])
    slot = Polygon((0,-6.55), (4,-6.55), (14,-9.3),
                   (14,9.3), (4,6.55), (0,6.55), align=None)
    return disk - Pos(Z=-1)*extrude(slot, amount=5)
