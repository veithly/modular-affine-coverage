import random
import unittest
from modular_routes import Routes


class TestRoutes(unittest.TestCase):
    def check_case(self, n, shifts, factors):
        index = Routes(n, iter(shifts), iter(factors))
        expected = [0] * n
        for x in range(n):
            for s in shifts:
                for f in factors:
                    expected[((x+s)*f) % n] |= 1 << x
        self.assertEqual([index.sources(y) for y in range(n)], expected)
        gap = next(((x, y) for y in range(n) for x in range(n)
                    if not (expected[y] >> x) & 1), None)
        self.assertEqual(index.first_gap(), gap)

    def test_exhaustive(self):
        for n in range(1, 7):
            subsets = [[j for j in range(n) if mask >> j & 1] for mask in range(1 << n)]
            for shifts in subsets:
                for factors in subsets:
                    self.check_case(n, shifts, factors)

    def test_nonunits_repeats_and_signs(self):
        rng = random.Random(90831)
        for _ in range(200):
            n = rng.randrange(1, 65)
            self.check_case(n, [rng.randrange(-128, 129) for _ in range(9)],
                            [rng.randrange(-128, 129) for _ in range(8)])

    def test_zero_and_singleton(self):
        self.assertEqual(Routes(1, [0], [0]).first_gap(), None)
        self.assertEqual(Routes(1, [], [0]).first_gap(), (0, 0))
        z = Routes(17, [4], [0])
        self.assertEqual(z.sources(0), (1 << 17) - 1)
        self.assertEqual(z.first_gap(), (0, 1))

    def test_periodicity(self):
        z = Routes(18, [-3, 7, 8], [2, 3, 9])
        for y in range(18):
            self.assertEqual(z.sources(y), z.sources(y - 90))

    def test_invalid(self):
        for n in [0, -2]:
            with self.assertRaises(ValueError):
                Routes(n, [], [])
        for args in [(True, [], []), (2, [1.0], []), (4, [], ["3"])]:
            with self.assertRaises(TypeError):
                Routes(*args)
        with self.assertRaises(TypeError):
            Routes(3, [1], [2]).sources(False)


if __name__ == "__main__":
    unittest.main()
