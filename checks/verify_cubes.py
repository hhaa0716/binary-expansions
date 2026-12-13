# SPDX-License-Identifier: MIT
"""Certified sparse counts of the leading N binary digits of K^3 and F^3.

K = sum_{j>=1} 2^(-2^j), F = sum_{j>=2} 2^(-F_j), F_1 = F_2 = 1.
The script never builds an N-digit integer except in small cross-checks.
It needs Python 3.10+ and the standard library. Run python -B verify_cubes.py.
The large case may use a few hundred MB of RAM. Pass --small to omit it.
"""

from argparse import ArgumentParser
from itertools import combinations_with_replacement
from math import comb


def positions(family, cutoff):
    """Sorted exponents <= cutoff in the defining series."""
    result = []
    a, b = (2, 0) if family == "K" else (1, 2)
    while a <= cutoff:
        result.append(a)
        if family == "K":
            a *= 2
        elif family == "F":
            a, b = b, a + b
        else:
            raise ValueError("family must be K or F")
    return result


def sparse_cube(exponents, N):
    """Return all occupied binary positions <= N of a finite dyadic cube.

    Each entry j represents 2^(-j). An extra term can duplicate the last
    exponent, so the multiplicity 1/3/6 must use the indices, not the values.
    Merging two copies at j gives one copy at j-1. No rounding is used.
    """
    occupied = set()
    triples = combinations_with_replacement(range(len(exponents)), 3)
    for i, j, k in triples:
        position = exponents[i] + exponents[j] + exponents[k]
        # 1, 3, 6 in binary have supports {0}, {0,1}, {1,2}.
        if i == k:
            shifts = (0,)
        elif i == j or j == k:
            shifts = (0, 1)
        else:
            shifts = (1, 2)
        for shift in shifts:
            p = position - shift
            while p in occupied:
                occupied.remove(p)
                p -= 1
            occupied.add(p)
    return {p for p in occupied if p <= N}


def dense_cube(exponents, N, cutoff):
    """Independent direct integer computation for small N."""
    numerator = sum(1 << (cutoff - p) for p in exponents)
    value = (numerator**3) >> (3 * cutoff - N)
    return {N - j for j in range(value.bit_length()) if (value >> j) & 1}


def certify(family, N, dense=False):
    """Bound x by truncation x_lo and x_hi = x_lo + 2^(-cutoff).

    All exponents omitted are distinct positive integers above cutoff,
    so their sum is at most 2^(-cutoff). We compare the full sparse
    supports, not just their cardinalities. If the two prefixes differ,
    increase the guard and repeat. Both cubes are less than one here.
    """
    for guard in (5, 10, 20, 40, 80):
        cutoff = N + guard
        lower = positions(family, cutoff)
        upper = lower + [cutoff]
        lo = sparse_cube(lower, N)
        hi = sparse_cube(upper, N)
        if dense and (
            lo != dense_cube(lower, N, cutoff) or hi != dense_cube(upper, N, cutoff)
        ):
            raise ArithmeticError(("sparse/dense mismatch", family, N))
        if lo == hi:
            if any(j < 1 for j in lo):
                raise ArithmeticError(("non-fractional position", family, N))
            pairs = sum(p + 1 in lo for p in lo)
            if dense:
                integer = sum(1 << (N - p) for p in lo)
                if (integer & (integer >> 1)).bit_count() != pairs:
                    raise ArithmeticError(("11 count", family, N))
            return len(positions(family, N)), len(lo), pairs, guard
    raise ArithmeticError(("insufficient guard", family, N))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--small", action="store_true", help="omit the larger rows above N=2^20"
    )
    args = parser.parse_args()
    checks = 0
    for family in ("K", "F"):
        # Include cases where N+5 is itself an occupied exponent.
        for N in list(range(1, 257)) + [511, 1024, 4095, 10000]:
            certify(family, N, dense=True)
            checks += 1
    print("Sparse versus direct integer prefix checks:", checks)
    print(
        "family   log2(N)    B_N(x)    B_N(x^3)  ratio B_N(x^3)/B_N(x)^3        #11        #11/B^3     guard"
    )
    expected = {
        ("K", 20): (20, 2228),
        ("F", 20): (29, 4818),
        ("K", 50): (50, 39058),
        ("F", 50): (72, 102385),
        ("K", 80): (80, 164088),
        ("F", 80): (115, 449534),
        ("K", 120): (120, 561328),
        ("F", 120): (173, 1594028),
    }
    powers = [6, 10, 15, 20] + ([] if args.small else [50, 80, 120])
    for m in powers:
        for family in ("K", "F"):
            n, value, pairs, guard = certify(family, 1 << m)
            if (family, m) in expected and (n, value) != expected[family, m]:
                raise ArithmeticError(("regression", family, m, n, value))
            # Only the displayed decimal ratio is approximate.
            print(
                f"{family:>3}{m:>12}{n:>10}{value:>12}{value / n**3:>23.10f}{pairs:>12}{pairs / n**3:>16.9f}{guard:>9}"
            )
    top = 20 if args.small else 120
    N = 1 << top
    low = positions("K", N + 5)
    ones = sparse_cube(low, N)
    if ones != sparse_cube(low + [N + 5], N):
        raise ArithmeticError("K cube bounds disagree")
    hist = [0] * (top + 1)
    hist11 = [0] * (top + 1)
    for j in ones:
        # Charge an occurrence of 11 to its right endpoint.
        bucket = (j - 1).bit_length()
        hist[bucket] += 1
        if j - 1 in ones:
            hist11[bucket] += 1
    total = total11 = 0
    for n in range(top + 1):
        total += hist[n]
        total11 += hist11[n]
        if n >= 4 and 3 * total != n**3 - 3 * n * n - 7 * n + 24:
            raise ArithmeticError(("cube formula", n, total))
        if n >= 4 and total11 != (n - 3) ** 2 + comb(n - 1, 3) + comb(n - 4, 2):
            raise ArithmeticError(("cube pair formula", n, total11))
    print("Both exact K cube formulas checked for n=4 through", top)
    print("Both bounding cubes agree in every reported prefix.")
    print("Finite counts do not establish the asymptotic formula.")


if __name__ == "__main__":
    main()
