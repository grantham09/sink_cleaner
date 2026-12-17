"""Run after pulldown.py. Dimensions in mm."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from math import hypot
from itertools import combinations

from build123d import Box, Pos, Rot, Torus, import_step
from pulldown import (Fit, design, hit, parts, face_gauge, PATTERNS, OUT, view,
                      GRIP_ID, GRIP_SECTION, VENT_COUNT)
from sprayer import drill, turned
import test_sprayer


class TestMount(unittest.TestCase):
    assert_clear = test_sprayer.TestRinser.assert_clear

    def test_face_and_aerator(self):
        f = Fit()
        items = parts(f)
        # Dummy tapered envelope with an oversized projecting central nozzle.
        head = turned([(0,-14),(18,-14),(18,0),(21.5,0),(13.25,88),(13.25,98),(0,98)])
        head += Pos(17, 0, 47)*Box(10, 12, 60)  # button housing estimate
        # The rigid socket can pass over the full rim at every insertion depth.
        sweep = drill((0,0,0), (0,0,1), f.face, 16)
        for body in (items["catcher"], face_gauge(f)):
            self.assert_clear(head, body)
            self.assert_clear(sweep, body)
        self.assert_clear(items['catcher'], drill((0,0,-52),(0,0,1),8,65))

    def test_grip_pocket(self):
        # Bound the room needed as the soft ring expands over the full rim.
        # This is a geometric envelope, not an elastomer force simulation.
        for face in (42, 43, 44):
            f = Fit(face=face)
            gauge = face_gauge(f)
            self.assertLess(GRIP_ID, face)
            expanded = Pos(Z=4.15)*Torus((face+GRIP_SECTION)/2, GRIP_SECTION/2)
            self.assert_clear(gauge, expanded)
            # The relaxed ring fits in the groove and catches on both lips.
            ring = parts(f)["grip_ring"]
            self.assert_clear(gauge, ring)
            for lift in (-2, 5):
                self.assertGreater(gauge.intersect(Pos(Z=lift)*ring).volume, 0)

    def test_overflow(self):
        body = parts(Fit())["catcher"]
        self.assertEqual(VENT_COUNT, 6)
        for index in range(6):
            vent = Rot(Z=60*index)*drill((16,0,-1.5), (1,0,-1), 5.4, 24)
            self.assert_clear(body, vent)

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
            p = parts(Fit(),pattern)
            shaft = Pos(Z=66)*p['catcher']
            rotor = Pos(Z=66)*p['rotor']
            for angle, lift in [(0,0),(31,0.2),(79,0.4)]:
                moving = Pos(Z=lift)*Rot(Z=angle)*rotor
                for fixed in [shaft,Pos(Z=66)*p['keeper'],Pos(Z=66)*p['ring']]:
                    self.assert_clear(moving, fixed)
            case = test_sprayer.TestRinser()
            case.d = design(pattern)
            case.parts = [shaft,rotor]
            case.test_continuous_feed()
            case.test_outlets()

    def test_view(self):
        with TemporaryDirectory() as tmp, patch("webbrowser.get"), patch("plotly.graph_objects.Figure.show") as show:
            path = view("steep", folder=Path(tmp))
            show.assert_called_once_with(renderer="browser", config={"displaylogo": False})
            self.assertEqual(path.name, "view-steep.html")
            html = path.read_text(encoding="utf-8")
            self.assertIn("steep rotor", html)
            self.assertIn('"name":"Catcher"', html)
            self.assertIn('"name":"Grip O-ring"', html)
            self.assertNotIn("Collar A", html)
            self.assertIn('"name":"Rotor"', html)
            self.assertNotIn('<script src=', html)

    def test_meshes(self):
        names = ['catcher','keeper','fit_gauge','face_gauge']
        for name in names + ['rotor_'+pattern for pattern in PATTERNS]:
            with self.subTest(name=name):
                test_sprayer.check_mesh(self, OUT/(name+'.stl'))
