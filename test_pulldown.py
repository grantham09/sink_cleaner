"""Run after pulldown.py. Dimensions in mm."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from math import hypot, pi, radians, sin
from itertools import combinations

from build123d import Box, Pos, Rot, import_step
from clamp import (CAM_GAP, FINGERS, FINGER_ARC, OPEN_RADIUS, PITCH, TRAVEL,
                   face_gauge, finger_travel, liner, tighten, seat, PRELOAD)
from pulldown import (Fit, design, example_head, hit, jet_speed, launch, parts,
                      PATTERNS, OUT, view, view_ocp, main)
from sprayer import drill, printable_bore, rotor as make_rotor, turned
import test_sprayer


class TestMount(unittest.TestCase):
    assert_clear = test_sprayer.TestRinser.assert_clear

    @classmethod
    def setUpClass(cls):
        cls.parts = parts(Fit())
        cls.gauge = face_gauge()

    def test_open_socket(self):
        # A 46 mm rim can pass both the cap and the relaxed fingers.
        sweep = drill((0,0,0), (0,0,1), 46, 22)
        for component in ("catcher", "collar", "liner"):
            self.assert_clear(self.parts[component], sweep)
        self.assert_clear(self.gauge, self.parts["liner"])
        self.assert_clear(self.parts["catcher"], drill((0,0,-52),(0,0,1),8,65))

    def test_screw_travel(self):
        nut = self.parts["collar"]
        for distance in (0, TRAVEL/2, TRAVEL):
            self.assert_clear(self.gauge, tighten(nut, distance))
        # Straight sliding by half a pitch must be blocked by the male thread.
        common = self.gauge.intersect(Pos(Z=-PITCH/2)*nut)
        self.assertGreater(sum(s.volume for s in common.solids()), 100)
        with self.assertRaises(ValueError):
            tighten(nut, TRAVEL+0.1)

    def test_size_range(self):
        # Check estimated first contact and button clearance, without assuming
        # a stiffness, clamping force or compression set for printed TPU.
        for size in (40,43,46):
            f = Fit(face=size)
            r = size/2
            d = finger_travel(f.face, f.taper)
            self.assertLess(d+CAM_GAP, TRAVEL)
            self.assertLess(FINGER_ARC*OPEN_RADIUS/(OPEN_RADIUS-d), 360/FINGERS)
            head = example_head(f, size)
            buttons = Pos(r-2,0,47)*Box(8,12,60)
            nut = tighten(self.parts["collar"], d+CAM_GAP)
            grip = liner(d)
            self.assert_clear(self.parts["catcher"], head)
            self.assert_clear(self.parts["collar"], buttons)
            self.assert_clear(nut, buttons)
            self.assert_clear(head, nut)
            self.assert_clear(head, grip)
            self.assert_clear(head, seat(f.aerator, f.projection, fitted=True))
            self.assert_clear(grip, nut)
            self.assert_clear(grip, self.parts["catcher"])
            self.assertAlmostEqual(grip.distance_to(head), 0, places=4)
        with self.assertRaises(ValueError):
            Fit(face=48)

    def test_retainer(self):
        shaft = self.parts["catcher"]
        clip = self.parts["retainer"]
        self.assert_clear(clip, shaft)
        # The clip can't slip over the lower lip or back out without flexing.
        for move in [Pos(Z=-1), Pos(X=-4)]:
            contact = (move*clip).intersect(shaft)
            self.assertGreater(sum(s.volume for s in contact.solids()), 0.1)
        contact = (Pos(Z=-1)*self.parts["rotor"]).intersect(clip)
        self.assertGreater(sum(s.volume for s in contact.solids()), 1)

    def test_direct_feed(self):
        body = self.parts["catcher"]
        # Solid shell across all former drain positions and below the inlet.
        for a,b,lo,hi in [(16.7,20.4,-30,-11), (4.2,8,-43,-13), (0,4,-64,-58)]:
            wall = turned([(a,lo), (b,lo), (b,hi), (a,hi)])
            self.assertAlmostEqual(body.intersect(wall).volume, wall.volume, places=4)
        probe = drill((0,0,-54),(0,0,1),8.1,58)
        self.assert_clear(body, probe)
        self.assert_clear(self.parts['seat'], probe)

    def test_aerator_seat(self):
        for diameter, projection in [(16,1.5), (18,3), (20,4.5)]:
            f = Fit(aerator=diameter, projection=projection)
            head = example_head(f, f.face)
            free = seat(diameter, projection)
            compressed = seat(diameter, projection, fitted=True)
            self.assertAlmostEqual(free.bounding_box().max.Z, PRELOAD-projection, places=5)
            self.assertAlmostEqual(compressed.distance_to(head), 0, places=5)
            self.assert_clear(compressed, head)
            for socket in [self.gauge, self.parts["catcher"]]:
                self.assert_clear(socket, free)
                self.assert_clear(socket, compressed)
                self.assert_clear(socket, head)
                # A straight pull meets the undercut, so the TPU foot has to flex.
                common = socket.intersect(Pos(Z=1.5)*free)
                self.assertGreater(sum(s.volume for s in common.solids()), 1)
        with self.assertRaises(ValueError):
            seat(25, 7)

    def test_reaction_velocity(self):
        f, d = Fit(), design()
        self.assertEqual(d.jet_d, 2.8)
        # Compare the analytical area to the actual swept cutter.
        area = printable_bore((0,0,0), (1,0,0), d.jet_d, 10).volume/10
        v = jet_speed(d, 2)
        self.assertAlmostEqual(v*4*area, 2*63.0901964, places=4)
        x,y,z,drop = launch(d,v,d.shallow)
        a,b,c,_ = launch(d,v,d.shallow,600)
        self.assertAlmostEqual(hypot(x,y,z),v)
        self.assertAlmostEqual(a,x)
        self.assertAlmostEqual(c,z)
        self.assertAlmostEqual(y-b,2*pi*d.rotor_r/100)
        self.assertGreater(b,0)
        self.assertAlmostEqual(hit(f,d,v,f.width/2,d.shallow),12.0,delta=.1)
        self.assertAlmostEqual(hit(f,d,v,f.width/2,d.shallow,600),17.7,delta=.1)
        for gpm in (1.5,2):
            for rpm in (0,600):
                for pitch in (d.shallow,d.steep):
                    for radius in (f.width/2, f.length/2):
                        self.assertTrue(0 < hit(f,d,jet_speed(d,gpm),radius,pitch,rpm) < f.depth)

    def test_assembly(self):
        assembly = import_step(OUT/'mount.step')
        self.assertTrue(assembly.is_valid)
        self.assertEqual(len(assembly.solids()), 6)
        for a,b in combinations(assembly.solids(),2):
            self.assert_clear(a,b)

    def test_adjustment(self):
        self.assertGreater(Fit().height - Fit().pull - 73, 25)
        self.assertLess(hit(Fit(pull=0),design(),2,190,8), 0)
        f=Fit()
        self.assertTrue(0 < hit(f,design(),2,f.width/2,8) < 30)
        self.assertTrue(0 < hit(f,design(),2,f.length/2,8) < f.depth)
        self.assertGreater(hit(f,design(),1.5,hypot(f.width,f.length)/2,8), f.depth)

    def test_rotors(self):
        for pattern in PATTERNS:
            p = self.parts
            shaft = Pos(Z=66)*p['catcher']
            rotor = make_rotor(design(pattern))
            for angle, lift in [(0,0),(31,-0.4),(79,0.4)]:
                moving = Pos(Z=lift)*Rot(Z=angle)*rotor
                for fixed in [shaft,Pos(Z=66)*p['retainer']]:
                    self.assert_clear(moving, fixed)
            case = test_sprayer.TestRinser()
            case.d = design(pattern)
            case.parts = [shaft,rotor]
            case.test_continuous_feed()
            case.test_outlets()

    def test_view_options(self):
        cases = [
            (["--view"], "ocp", "standard", True),
            (["--view", "ocp", "--no-open"], "ocp", "standard", False),
            (["--view", "assembly", "--pattern", "reach"], "html", "reach", True),
            (["--view", "--no-open"], "html", "standard", False),
        ]
        for options, target, pattern, launch in cases:
            with (self.subTest(options=options), patch("sys.argv", ["pulldown.py", *options]),
                  patch("pulldown.view_ocp") as ocp, patch("pulldown.view") as html):
                main()
                viewers = {"ocp": ocp, "html": html}
                viewers[target].assert_called_once_with(pattern, launch)
                self.assertEqual(ocp.call_count + html.call_count, 1)

    def test_view_ocp(self):
        with (patch("pulldown.parts", return_value=self.parts) as model,
              patch("ocp_vscode.comms.port_check", return_value=True),
              patch("ocp_vscode.get_port", return_value=3939),
              patch("ocp_vscode.set_port"), patch("ocp_vscode.show") as show):
            view_ocp("steep")
            model.assert_called_once_with(Fit(), "steep")
            show.assert_called_once()
            self.assertEqual(show.call_args.args, tuple(self.parts.values()))
            self.assertEqual(show.call_args.kwargs["names"],
                             ["Body and shaft", "Screw collar", "TPU collet", "TPU inlet seat", "Rotor", "Snap clip"])
            self.assertEqual(len(show.call_args.kwargs["colors"]), 6)

    def test_view(self):
        with TemporaryDirectory() as tmp, patch("webbrowser.get"), patch("plotly.graph_objects.Figure.show") as show:
            path = view("steep", folder=Path(tmp))
            show.assert_called_once_with(renderer="browser", config={"displaylogo": False})
            self.assertEqual(path.name, "view-steep.html")
            html = path.read_text(encoding="utf-8")
            self.assertIn("steep rotor", html)
            self.assertIn('"name":"Body and shaft"', html)
            self.assertIn('"name":"TPU inlet seat"', html)
            self.assertIn('"name":"TPU collet"', html)
            self.assertIn('"name":"Screw collar"', html)
            self.assertIn('"name":"Rotor"', html)
            self.assertIn('"name":"Snap clip"', html)
            self.assertNotIn("O-ring", html)
            self.assertNotIn('<script src=', html)

    def test_overhangs(self):
        # Check the actual bed-oriented mesh. A 50 degree limit from vertical
        # allows for faceting of the nominal 44 degree cone at the arch seams.
        # This catches flat ledges, round port roofs and flipped print parts.
        for name in ["catcher", "face_gauge", "collar", "liner", "seat", "retainer",
                     "fit_gauge", *("rotor_"+pattern for pattern in PATTERNS)]:
            with self.subTest(name=name):
                facets = struct.iter_unpack("<12fH", (OUT/(name+".stl")).read_bytes()[84:])
                worst = max(-f[2] for f in facets if max(f[5], f[8], f[11]) > 0.001)
                self.assertLessEqual(worst, sin(radians(50)))

    def test_meshes(self):
        names = ['catcher','collar','liner','seat','retainer','fit_gauge','face_gauge']
        for name in names + ['rotor_'+pattern for pattern in PATTERNS]:
            with self.subTest(name=name):
                test_sprayer.check_mesh(self, OUT/(name+'.stl'))
