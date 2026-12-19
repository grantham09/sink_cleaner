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
SEAT_FLOOR = -9.3
PRELOAD = 0.3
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
    """Identical threads, dry ledge and central inlet on both sockets.

    The small TPU foot snaps behind the 18 mm throat. The water bore
    narrows below its flat base. The shower nozzles clear the lower recess.
    """
    return [(34.5,-19), (34.5,-18), (31.5,-18), (31.5,-2.5),
            (31,-2), (28.15,-2), (28.15,FLOOR), (16.25,FLOOR),
            (16.25,-10.5), (11.35,-10.5), (11.35,-7.2), (9,-7.2),
            (9,-7.6), (9.8,-8.6), (9.8,SEAT_FLOOR), (6.3,SEAT_FLOOR),
            (4.1,-12.6)]


def keyed_body(body):
    # Three shallow pockets prevent the flexible liner turning with the collar.
    for a in (0, 120, 240):
        body -= Rot(Z=a)*drill((27.25,0,FLOOR), (0,0,1), 4.2, 4)
    return body + thread()


def face_gauge():
    """Dry-fit socket including the seat pocket, with an open bottom."""
    return keyed_body(turned([*socket_profile(), (4.1,-19)]))


def seat(aerator, projection, fitted=False):
    """Snap-in TPU face seal. Only its relaxed state is for printing.

    The top annulus lands on the solid surround of the central aerator.
    The fitted illustration shortens the flexible wall by PRELOAD.
    """
    if not (16 <= aerator <= 20 and 1.5 <= projection <= 4.5):
        raise ValueError("Seat expects a 16–20 mm center rim projecting 1.5–4.5 mm")
    lip = aerator/2 - 2
    top = -projection + (0 if fitted else PRELOAD)
    waist = -7.2 + 0.46*(top + 7.2)
    return turned([
        (6.3,SEAT_FLOOR), (9.5,SEAT_FLOOR), (9.5,-8.8),
        (8.65,-7.8), (8.65,-7.2), (7.6,waist),
        (lip+1.2,top), (lip,top), (6.4,waist), (6.3,-7.2),
    ])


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
    # Interrupted ledge: the grip locates the outer rim without forming
    # a second pressure seal around the entire spray head.
    relief = revolve(Plane.XZ * Polygon(
        (18,-2.2), (24,-2.2), (24,1), (18,1), align=None),
        axis=Axis.Z, revolution_arc=14)
    for a in range(0,360,60):
        base -= Rot(Z=a-7)*relief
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
