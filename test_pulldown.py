"""Run after pulldown.py. Dimensions in mm."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from math import hypot
from itertools import combinations

from build123d import Box, Pos, Rot, import_step
from pulldown import Fit, design, hit, parts, PATTERNS, OUT, view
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
        for key in ['catcher', 'collar_half', 'other_half']:
            self.assert_clear(head, items[key])
        self.assert_clear(items['catcher'], drill((0,0,-52),(0,0,1),8,65))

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
            self.assertIn('"name":"Rotor"', html)
            self.assertNotIn('<script src=', html)

    def test_meshes(self):
        names = ['catcher','collar_half','keeper','fit_gauge','face_gauge']
        for name in names + ['rotor_'+pattern for pattern in PATTERNS]:
            with self.subTest(name=name):
                test_sprayer.check_mesh(self, OUT/(name+'.stl'))
