"""Run after pulldown.py. Dimensions in mm."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from math import hypot, radians, sin
from itertools import combinations

from build123d import Box, Pos, Rot, import_step
from clamp import (CAM_GAP, FINGERS, FINGER_ARC, OPEN_RADIUS, PITCH, TRAVEL,
                   face_gauge, finger_travel, liner, tighten)
from pulldown import Fit, design, hit, parts, PATTERNS, OUT, view, view_ocp, main, DRAIN_COUNT
from sprayer import drill, rotor as make_rotor, turned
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
            head = turned([(0,-11),(18,-11),(18,0),(r,0),(r-88*f.taper,88),(0,88)])
            buttons = Pos(r-2,0,47)*Box(8,12,60)
            nut = tighten(self.parts["collar"], d+CAM_GAP)
            grip = liner(d)
            self.assert_clear(self.parts["catcher"], head)
            self.assert_clear(self.parts["collar"], buttons)
            self.assert_clear(nut, buttons)
            self.assert_clear(head, nut)
            self.assert_clear(head, grip)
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

    def test_downward_drainage(self):
        body = self.parts["catcher"]
        # Continuous material all the way around the old vent band.
        skin = turned([(21,-22), (22.5,-22), (22.5,-5), (21,-5)])
        self.assertAlmostEqual(body.intersect(skin).volume, skin.volume, places=4)
        self.assertEqual(DRAIN_COUNT, 8)
        for index in range(8):
            # Water has a path from the cup to below the rotor at all times.
            probe = Rot(Z=45*index)*drill((18.55,0,-75),(0,0,1),3.4,71)
            self.assert_clear(body, probe)
        self.assertGreater(16.75, max(design(n).rotor_r for n in PATTERNS))

    def test_assembly(self):
        assembly = import_step(OUT/'mount.step')
        self.assertTrue(assembly.is_valid)
        self.assertEqual(len(assembly.solids()), 5)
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
                             ["Catcher", "Screw collar", "TPU collet", "Rotor", "Snap clip"])
            self.assertEqual(len(show.call_args.kwargs["colors"]), 5)

    def test_view(self):
        with TemporaryDirectory() as tmp, patch("webbrowser.get"), patch("plotly.graph_objects.Figure.show") as show:
            path = view("steep", folder=Path(tmp))
            show.assert_called_once_with(renderer="browser", config={"displaylogo": False})
            self.assertEqual(path.name, "view-steep.html")
            html = path.read_text(encoding="utf-8")
            self.assertIn("steep rotor", html)
            self.assertIn('"name":"Catcher"', html)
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
        for name in ["catcher", "face_gauge", "collar", "liner", "retainer",
                     "fit_gauge", *("rotor_"+pattern for pattern in PATTERNS)]:
            with self.subTest(name=name):
                facets = struct.iter_unpack("<12fH", (OUT/(name+".stl")).read_bytes()[84:])
                worst = max(-f[2] for f in facets if max(f[5], f[8], f[11]) > 0.001)
                self.assertLessEqual(worst, sin(radians(50)))

    def test_meshes(self):
        names = ['catcher','collar','liner','retainer','fit_gauge','face_gauge']
        for name in names + ['rotor_'+pattern for pattern in PATTERNS]:
            with self.subTest(name=name):
                test_sprayer.check_mesh(self, OUT/(name+'.stl'))
