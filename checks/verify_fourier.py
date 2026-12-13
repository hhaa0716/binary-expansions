# SPDX-License-Identifier: MIT
"""Exact checks for the example and the cylinder bounds in Paper 02.

No complex floating-point arithmetic is needed. The example is evaluated at
a primitive fifteenth root of unity. All interval tests use integer products.
"""

from fractions import Fraction


def rotations(w, length):
    """Numerators, over 2**length - 1, of the successive periodic tails."""
    modulus = (1 << length) - 1
    return [(w << j) % modulus for j in range(length)]


def exact_moment(measure, k):
    # Entry (c, j) represents mass c/12 at j/15. Reduce modulo Phi_15.
    phi = (1, -1, 0, 1, -1, 1, 0, -1, 1)
    terms = [0] * 15
    for c, j in measure:
        terms[k * j % 15] += c
    for degree in range(14, 7, -1):
        multiple = terms[degree]
        for i, a in enumerate(phi):
            terms[degree - 8 + i] -= multiple * a
    if any(terms[1:]):
        raise ArithmeticError(("moment not rational", k, terms))
    return Fraction(terms[0], 12)


def example():
    violating = [(3, j) for j in rotations(0b1100, 4)]
    avoiding = [(2, 0)] + [(5, 5 * j) for j in rotations(0b01, 2)]
    for k in (1, 2, 3):
        a, b = exact_moment(violating, k), exact_moment(avoiding, k)
        if a != Fraction(-1, 4) or b != (1 if k == 3 else a):
            raise ArithmeticError((k, a, b))
        print(f"k={k}   orbit(1100)={a}   mixture={b}")


def intervals():
    # Check every nonconstant word, including periods below the run length.
    # Word tests are independent of the arithmetic tests on cyclic rotations.
    for r in range(2, 6):
        count = violations = 0
        b = 1 << r
        for length in range(2, 13):
            modulus = (1 << length) - 1
            for w in range(1, modulus):
                bits = format(w, f"0{length}b")
                pattern = "1" * r in bits * (r + 1)
                tails = rotations(w, length)
                hit = any(
                    2 * (b - 1) * modulus <= 2 * b * j < (2 * b - 1) * modulus
                    for j in tails
                )
                below_bound = (b - 1) * max(tails) <= (b - 2) * modulus
                if hit != pattern or below_bound == pattern:
                    raise ArithmeticError((r, bits, hit, below_bound))
                count += 1
                violations += int(hit)
        print(
            f"r={r}   words={count}   violating={violations}   avoiding={count - violations}"
        )


if __name__ == "__main__":
    example()
    intervals()
    print("All finite checks passed.")
