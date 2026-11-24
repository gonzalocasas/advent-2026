import json
from collections import Counter
from itertools import combinations, pairwise
import unittest

from study.harness import CLUSTERS, ROOT, plan, power_routes


class HarnessChecks(unittest.TestCase):
    def setUp(self):
        self.layout = json.loads((ROOT / "outputs/clusters/layout.json").read_text())
        self.houses, self.contacts, self.pixels, self.routes, self.feeds, self.lamps = plan(self.layout)

    def test_pickups_fit_and_match_the_data_chain(self):
        self.assertEqual([pixel[2] for pixel in self.pixels], list(range(72)))
        self.assertEqual(Counter(pixel[0] for pixel in self.pixels), {n: 3 for n in self.houses})
        self.assertEqual(Counter(pixel[1] for pixel in self.pixels), {i: 18 for i in range(1, 5)})
        for number, _, _, _, x, y, rise in self.pixels:
            house = self.houses[number]
            self.assertLess(abs(x - house.x), house.w / 2)
            self.assertLess(abs(y - house.y), house.d / 2)
            self.assertEqual(rise, house.elevation)
        chain = ["XIAO", *(n for _, ids, _ in CLUSTERS for n in ids)]
        self.assertEqual([(a, b) for a, b, _, _ in self.routes], list(pairwise(chain)))

    def test_runs_fit_the_base_without_shared_data_segments(self):
        width, depth = (self.layout["base"][key] for key in ("width", "depth"))
        data = [points for _, _, _, points in self.routes]
        power = [points for _, _, points in power_routes(self.feeds, self.lamps, depth)]
        for points in data + power:
            for x, y in points:
                self.assertTrue(0 <= x <= width and 0 <= y <= depth)
            for a, b in pairwise(points):
                self.assertTrue(a[0] == b[0] or a[1] == b[1])
        for (a, b), (c, d) in combinations([segment for route in data for segment in pairwise(route)], 2):
            for axis in (0, 1):
                if a[axis] == b[axis] == c[axis] == d[axis]:
                    along = 1 - axis
                    self.assertGreaterEqual(
                        max(min(a[along], b[along]), min(c[along], d[along])),
                        min(max(a[along], b[along]), max(c[along], d[along])),
                    )
