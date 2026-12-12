"""A cumulative integral reference, independent of the overlap implementation."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.temporal_exchange import exchange


def integral(edges, rates, t):
    stock = Fraction()
    for i, rate in enumerate(rates):
        if t <= edges[i + 1]:
            return stock + Fraction(rate) * (Fraction(t) - Fraction(edges[i]))
        stock += Fraction(rate) * (Fraction(edges[i + 1]) - Fraction(edges[i]))
    raise AssertionError('outside support')


class ExchangeTests(unittest.TestCase):
    def test_independent_integrals(self):
        for edges, rates, target in [
            ([0, 2, 3], [4, 4], [0, 1, 1.5, 3]),
            ([0, 1, 2, 6], [0, 4, 0], [0, 3, 6]),
            ([0, 1, 4], [0, 3], [0, 0.1, 0.3, 1.8, 4]),
            ([1, 3, 7], [1, 2], [1, 3, 7]),
            ([1, 7], [0], [1, 2, 3, 7]),
            ([0, 0.1, 0.5], [1, 0.4], [0, 0.2, 0.5]),
        ]:
            for unit in ('kg/s', 'm3/s'):
                with self.subTest(target=target, unit=unit):
                    report = exchange(edges, rates, target, unit, unit)
                    cumulative = [integral(edges, rates, t) for t in target]
                    for i, value in enumerate(report.rates):
                        expected = (cumulative[i + 1] - cumulative[i]) / (Fraction(target[i + 1]) - Fraction(target[i]))
                        self.assertAlmostEqual(value, float(expected), delta=abs(float(expected)) * 1e-12)
                    self.assertEqual(len(report.rates), len(target) - 1)
                    self.assertAlmostEqual(report.output_total, float(cumulative[-1]),
                                           delta=float(cumulative[-1]) * 1e-12)
                    self.assertEqual(report.unit, unit)

    def test_mass_and_pulse_timing_are_distinct(self):
        pulse = exchange([0, 1, 4], [8, 0], [0, 4], 'kg/s', 'kg/s')
        self.assertEqual(pulse.rates, (2.0,))
        self.assertEqual(pulse.input_total, pulse.output_total)
        self.assertEqual(pulse.half_total_shift_s, 1.5)
        self.assertIsNone(exchange([0, 3], [0], [0, 3], 'kg/s', 'kg/s').half_total_shift_s)

    def test_reject_missing_or_malformed_support(self):
        for edges, rates, target in [
            ([0, 1], [1], [0, 2]), ([0, 1], [1], [0.1, 1]), ([-1, 1], [1], [-1, 1]),
            ([0, 1, 1], [1, 1], [0, 1]), ([0, 1], [1], [0, 0, 1]),
            ([0, 1, 2], [1], [0, 2]), ([0, 1, 2], [1, None], [0, 2]),
            ([0, 1], [float('nan')], [0, 1]), ([0, 1], [-1], [0, 1]),
            ([0, 1], [True], [0, 1]), ([0, 2], [1], [0, float('inf'), 2]),
            ([0, 2], [1], [0, 1.5, 1, 2]), ([0], [], [0]), ([0, 2], [1e308], [0, 2])
        ]:
            with self.subTest(edges=edges, rates=rates, target=target), self.assertRaises(ValueError):
                exchange(edges, rates, target, 'kg/s', 'kg/s')
        for units in [('kg/s', 'm3/s'), ('kg', 'kg'), ('', '')]:
            with self.assertRaises(ValueError):
                exchange([0, 1], [1], [0, 1], *units)
