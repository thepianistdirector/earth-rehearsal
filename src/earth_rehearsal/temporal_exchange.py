"""Conservative interval_mean_rate exchange for the synthetic temporal control.

Bounds are elapsed seconds. One value covers each consecutive pair of bounds.
Gaps and missing rates are rejected. Never substitute zero or interpolate them.
"""
from dataclasses import dataclass
from fractions import Fraction
import math


@dataclass(frozen=True)
class Exchange:
    rates: tuple[float, ...]
    unit: str
    input_total: float
    output_total: float
    half_total_shift_s: float | None


def _values(values, name):
    if not isinstance(values, (list, tuple)) or len(values) > 10_001:
        raise ValueError(f'{name} requires a sequence covering at most 10000 intervals')
    for value in values:
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError(f'{name} requires finite nonnegative numbers without gaps')
    return tuple(map(Fraction, values))


def _bounds(values, name):
    edges = _values(values, name)
    if len(edges) < 2 or any(a >= b for a, b in zip(edges, edges[1:])):
        raise ValueError(f'{name} must contain strictly increasing interval bounds')
    return edges


def _represent(quantity):
    result = float(quantity)
    if not math.isfinite(result) or (quantity and result == 0):
        raise ValueError('quantity outside representable range')
    return result


def _timing(edges, rates):
    amounts = [rate * (b - a) for rate, a, b in zip(rates, edges, edges[1:])]
    total = sum(amounts, Fraction())
    remaining = total / 2
    for start, rate, amount in zip(edges, rates, amounts):
        if rate and remaining <= amount:
            return total, start + remaining / rate
        remaining -= amount
    return total, None


def exchange(source_edges, rates, target_edges, source_unit, target_unit):
    """Map up to 10,000 intervals with exact overlaps and one rounding per rate.

    Return totals in kg or m3 and a signed shift in seconds (target minus
    source) at the earliest half-total crossing. An empty load has no crossing.
    Totals and timing are recomputed from the rounded output rates.
    """
    if source_unit not in ('kg/s', 'm3/s') or source_unit != target_unit:
        raise ValueError('matching kg/s or m3/s interval mean rates required')
    try:
        src = _bounds(source_edges, 'source')
        dst = _bounds(target_edges, 'target')
        values = _values(rates, 'rates')
        if len(values) != len(src) - 1:
            raise ValueError('one interval mean required per source interval')
        if (src[0], src[-1]) != (dst[0], dst[-1]):
            raise ValueError('outer bounds must match exactly, no extrapolation')

        output = []
        index = 0
        for start, end in zip(dst, dst[1:]):
            amount = Fraction()
            cursor = start
            while cursor < end:
                stop = min(end, src[index + 1])
                amount += (stop - cursor) * values[index]
                if stop == src[index + 1]:
                    index += 1
                cursor = stop
            output.append(_represent(amount / (end - start)))
        before, first = _timing(src, values)
        after, second = _timing(dst, tuple(map(Fraction, output)))
        if abs(before - after) > before / 10**12:
            raise ValueError('rounded rates do not conserve the interval total')
        shift = None if first is None else _represent(second - first)
        return Exchange(tuple(output), source_unit, _represent(before), _represent(after), shift)
    except OverflowError as exc:
        raise ValueError('quantity outside representable range') from exc
