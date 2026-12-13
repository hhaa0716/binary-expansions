# SPDX-License-Identifier: MIT
"""Exact checks for the cyclic inequality in Paper 03. Python 3.10+, no third-party modules."""

from fractions import Fraction as F
from math import gcd, lcm


def check(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


def coeff(p, q, theta):
    h = F(1, 1 << q)
    v = h / (1 - h) ** 2

    def B(M, L):
        s = M * h / (1 - h) + theta * (q * M - p * L) * v
        for r in range(1, p):
            a = r * q // p
            s += F(1, 1 << (a + 1)) * (
                ((2 + a) * M - r * L) / (1 - h) + (q * M - p * L) * v
            )
        return s

    A, R, C = B(1, 0), B(0, 1), v * min(1 - theta, theta - F(1, 2)) / 2
    d = lcm(A.denominator, R.denominator, C.denominator)
    return int(A * d), int(R * d), int(C * d), d


def data(w, L):
    D = (1 << L) - 1
    M = w.bit_count()
    # t_j has numerator equal to left rotation j of the L-bit word.
    k = sum(
        ((w << j) & D) + (w >> (L - j)) for j in range(1, L + 1) if w & (1 << (L - j))
    )
    return D, M, k


def changes(w, L, D, q):
    r = ((1 << q) - 1) * w % D
    return (r ^ (((r << 1) & D) + (r >> (L - 1)))).bit_count()


def checks():
    profiles = [(p, q) for q in range(2, 14) for p in range(1, q) if gcd(p, q) == 1]
    pars = [
        (p, q, coeff(p, q, theta))
        for p, q in profiles
        for theta in (F(1, 2), F(3, 4), F(1))
    ]
    count = 0
    for L in range(1, 14):
        for w in range(1 << L):
            D, M, k = data(w, L)
            G = {q: changes(w, L, D, q) for q in range(2, 14)}
            for p, q, (A, R, C, d) in pars:
                check(d * k >= D * (A * M + R * L + C * G[q]), (L, w, p, q, A, R, C, d))
                count += 1
    print(
        "Profiles:",
        len(profiles),
        "word/profile pairs:",
        count // 3,
        "inequalities:",
        count,
    )
    count = 0
    for p, q in profiles:
        A, R, C, d = coeff(p, q, F(3, 4))
        for eps in (-1, 1):
            M = next(m for m in range(64, 64 + p) if (q * m + eps) % p == 0)
            L = (q * M + eps) // p
            w = sum(1 << (L - 1 - (i * L // M)) for i in range(M))
            D, m, k = data(w, L)
            check(m == M and changes(w, L, D, q) == 2, ("defect", p, q, eps))
            excess = F(k, D) - F(A * M + R * L + 2 * C, d)
            check(0 <= excess < F(1, 2**32), ("excess", p, q, eps, excess))
            count += 1
    print("Single-defect samples:", count, "absolute slack below 2^-32.")


def tent_cycles():
    """Compute the variance and the change frequency on the reflected cycles."""
    count = 0
    for r in range(5, 160, 2):
        D = 1 + (1 << r)
        start = F(5, 24) + F(1, 8 * D)
        point = start
        variance = g = F(0)
        for _ in range(r):
            for t in (point, 1 - point):
                variance += (t - F(1, 2)) ** 2 / (2 * r)
                if F(1, 4) <= (3 * t) % 1 < F(3, 4):
                    g += F(1, 2 * r)
            point = min(2 * point, 1 - 2 * point)
        # S_(1/2) is the uniform measure on {1/3,2/3}.
        gap = variance - F(1, 36) - g / 27
        check(point == start and g == F(3, r), ("tent cycle", r))
        check(gap == g / (9 * D), ("refined cost", r, gap))
        count += 1
    print("Reflected tent cycles with exact remainder:", count)


def mixed_cycles():
    """Directly evaluate the two-orbit construction without supporting lines."""

    def balanced(M, L, q):
        w = sum(1 << (L - 1 - (i * L // M)) for i in range(M))
        D, ones, k = data(w, L)
        check(ones == M, (M, L))
        return F(M * D + 2 * k, 3 * D), changes(w, L, D, q)

    count = 0
    for q in range(3, 14):
        for p in range(1, q):
            if gcd(p, q) != 1:
                continue
            baseline, zero = balanced(p, q, q)
            check(zero == 0, (p, q))
            for n in range(4, 15):
                total = changes_total = length = 0
                for eps in (-1, 1):
                    M = n * p + (-eps * pow(q, -1, p)) % p
                    L = (q * M + eps) // p
                    second_moment_sum, gamma = balanced(M, L, q)
                    check(gamma == 2, (p, q, eps, M, L))
                    total += second_moment_sum
                    changes_total += gamma
                    length += L
                g = F(changes_total, length)
                gap = (
                    total / length
                    - baseline / q
                    - F(1 << q, 12 * ((1 << q) - 1) ** 2) * g
                )
                # 2/g = length/2. Square to avoid using irrational values.
                check(gap > 0, ("strict gap", p, q, n))
                ratio_sq = (gap / g) ** 2 * (1 << length)
                check(F(1, 360 * 4**q) ** 2 <= ratio_sq, ("lower bound", p, q, n))
                count += 1
    print("Two-orbit mixtures with verified lower bound:", count)


if __name__ == "__main__":
    checks()
    tent_cycles()
    mixed_cycles()
    print("All checks passed.")
