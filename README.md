# Modular affine coverage

A dependency-free Python 3.9+ index for circular schedules and modular
state machines. Pick any shift and any factor independently, then map
a starting slot x to `(x + shift) * factor % modulus`. Test a destination
without iterating over the starting slots, or find the first unreachable pair.
Factors need not be invertible.

    >>> from modular_routes import Routes
    >>> table = Routes(6, [0], [2])
    >>> bin(table.sources(4))  # starts 2 and 5 can reach 4
    '0b100100'
    >>> table.first_gap()     # (source, target), target ordered first
    (1, 0)
    >>> Routes(5, range(5), [1]).first_gap() is None
    True

The modulus must be a positive integer. Inputs may be empty, repeated,
negative or given as one-shot iterables. All numbers except the modulus are
reduced modulo it. Non-integers and booleans are rejected. Bit i in the
result of `sources(y)` represents start i. A return value of None from
`first_gap()` means every pair is possible.

For a factor b and modulus n, put d = gcd(b, n). A destination y is possible
only when d divides y. Divide the congruence by d and invert b/d modulo n/d.
The resulting starts are one translation of the negated shifts, repeated
with period n/d. We pack these periodic sets into Python integers and use
rotations and bitwise unions for queries. At most one n-bit mask is stored
per distinct gcd, plus the inverse table. Each query takes at most one
n-bit rotation per distinct factor, not one per source and factor. This
approach is intended for moderate n since its bitsets grow linearly with n.

Run `python3 -B -m unittest -v` and `python3 -B -m doctest README.md`.
Tests compare all 5,460 pairs of subsets for moduli 1 through 6 to direct
enumeration, and also exercise 200 deterministic randomized cases.

MIT license.
