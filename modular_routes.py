"""Bitset preimage queries on a cyclic ring. No dependencies."""
from math import gcd


def _int(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("expected an integer, not a boolean or a non-integer")
    return value


class Routes:
    """Index x -> (x + shift) * factor modulo modulus.

    Bit i of sources(y) is 1 exactly when i can reach y. Shifts and factors
    are chosen independently. Iterables are consumed only during construction.
    """

    def __init__(self, modulus, shifts, factors):
        n = _int(modulus)
        if n < 1:
            raise ValueError("modulus must be positive")
        self.modulus = n
        self._mask = (1 << n) - 1
        shifts = {_int(a) % n for a in shifts}
        factors = {_int(b) % n for b in factors}
        groups = {}
        for factor in factors:
            d = gcd(factor, n)
            groups.setdefault(d, []).append(pow(factor // d, -1, n // d))
        self._groups = []
        for d in sorted(groups):
            period = n // d
            base = 0
            for a in shifts:
                base |= 1 << ((-a) % period)
            # Repeat the period d times without a loop over all lifts.
            lifted = base * (self._mask // ((1 << period) - 1))
            self._groups.append((d, period, lifted, tuple(groups[d])))

    def sources(self, y):
        """Return a nonnegative integer encoding all source residues."""
        n = self.modulus
        y = _int(y) % n
        result = 0
        for d, period, lifted, inverses in self._groups:
            q, remainder = divmod(y, d)
            if remainder:
                continue
            for inv in inverses:
                i = q * inv % period
                result |= ((lifted << i) & self._mask) | (lifted >> (n - i))
                if result == self._mask:
                    return result
        return result

    def first_gap(self):
        """Return a missing (source, target), ordered by target then source."""
        for y in range(self.modulus):
            missing = self._mask ^ self.sources(y)
            if missing:
                return (missing & -missing).bit_length() - 1, y
        return None
