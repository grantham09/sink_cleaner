"""Run after uv run sprayer.py from this directory."""
import struct
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

from build123d import Pos, Rot, import_step
from sprayer import Design, drill, jets, model, turned


class TestRinser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = Design()
        cls.parts = model(cls.d)

    def assert_clear(self, a, b):
        common = a.intersect(b)
        self.assertLess(sum(s.volume for s in common.solids()) if common else 0, 1e-6)

    def test_assembly(self):
        for a, b in combinations(self.parts, 2):
            self.assert_clear(a, b)
        shaft, rotor, cap, ring = self.parts
        for angle, lift in [(30, 0.2), (72, 0.4)]:
            moving = Pos(Z=lift)*Rot(Z=angle)*rotor
            for stationary in [shaft, cap, ring]:
                self.assert_clear(moving, stationary)

    def test_continuous_feed(self):
        shaft, rotor = self.parts[:2]
        self.assert_clear(shaft, drill((0, 0, 14), (0, 0, 1), 8, 48))
        for x, y in [(1, 0), (0, 1)]:
            self.assert_clear(shaft, drill((-9*x, -9*y, self.d.jet_z), (x, y, 0), 4, 18))
        # A complete ring of empty space joins the four ports at every angle.
        z = self.d.jet_z
        channel = turned([(7.6, z-2), (10, z-2), (10, z+2), (7.6, z+2)])
        self.assert_clear(shaft, channel)
        self.assert_clear(rotor, channel)

    def test_outlets(self):
        shaft, rotor = self.parts[:2]
        paths = list(jets(self.d))
        self.assertEqual(len(paths), 4)
        for mouth, direction, length in paths:
            x, y, _ = mouth
            dx, dy, dz = direction
            self.assertGreater(x*dy-y*dx, 0)  # consistent torque
            self.assertLess(dz, 0)
            start = tuple(o-2*u for o, u in zip(mouth, direction))
            probe = drill(start, direction, self.d.jet_d-0.05, length+5)
            self.assert_clear(rotor, probe)
            self.assert_clear(shaft, probe)
            self.assert_clear(shaft, Pos(Z=0.4)*probe)
        for axis in [0, 1]:
            self.assertAlmostEqual(sum(v[axis] for _, v, _ in paths), 0)

    def test_step(self):
        assembly = import_step('output/rinser.step')
        self.assertTrue(assembly.is_valid)
        self.assertEqual(len(assembly.solids()), 4)
        self.assertAlmostEqual(sum(s.volume for s in assembly.solids()),
                               sum(p.volume for p in self.parts), delta=0.1)

    def test_print_files(self):
        for name in ['rotor', 'keeper', 'spindle', 'fit_gauge']:
            with self.subTest(name=name):
                check_mesh(self, Path(f"output/{name}.stl"))


def check_mesh(self, path):
    data = path.read_bytes()
    self.assertEqual(len(data), 84+50*struct.unpack_from('<I', data, 80)[0])
    edges = Counter()
    for t in struct.iter_unpack('<12fH', data[84:]):
        a, b, c = t[3:6], t[6:9], t[9:12]
        edges.update([(a,b), (b,c), (c,a)])
    self.assertEqual(min(a[2] for a,b in edges), 0)
    self.assertTrue(all(a != b and n == 1 and edges[b,a] == 1
                        for (a,b), n in edges.items()))


if __name__ == '__main__':
    unittest.main()
