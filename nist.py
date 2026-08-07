"""
nist.py

Module 9b: NIST SP800-22 Subset

Implements a practical subset of the NIST Statistical Test Suite for
randomness (SP 800-22), sufficient for an academic evaluation:
  - Frequency (Monobit) Test        [reused from statistics.py]
  - Block Frequency Test
  - Runs Test                       [reused from statistics.py]
  - Longest Run of Ones in a Block
  - Cumulative Sums (Cusum) Test

Each test returns a p-value; by NIST convention, p_value >= 0.01 means
the sequence passes that test at the 1% significance level.
"""

import math
from typing import Dict, List

from statistics import monobit_frequency, runs_test


def block_frequency_test(bits: List[int], block_size: int = 128) -> Dict:
    n = len(bits)
    num_blocks = n // block_size
    if num_blocks == 0:
        return {"p_value": None, "pass": False, "reason": "Sequence too short for block size"}

    chi_sq = 0.0
    for i in range(num_blocks):
        block = bits[i * block_size:(i + 1) * block_size]
        pi = sum(block) / block_size
        chi_sq += (pi - 0.5) ** 2

    chi_sq *= 4 * block_size
    p_value = _igamc(num_blocks / 2, chi_sq / 2)
    return {"num_blocks": num_blocks, "chi_sq": chi_sq, "p_value": p_value, "pass": p_value >= 0.01}


def longest_run_test(bits: List[int]) -> Dict:
    """Simplified longest-run-of-ones test using 8-bit blocks (small-sequence variant, M=8)."""
    block_size = 8
    n = len(bits)
    num_blocks = n // block_size
    if num_blocks == 0:
        return {"p_value": None, "pass": False, "reason": "Sequence too short"}

    v_counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for i in range(num_blocks):
        block = bits[i * block_size:(i + 1) * block_size]
        longest = _longest_run_of_ones(block)
        if longest <= 1:
            v_counts[1] += 1
        elif longest == 2:
            v_counts[2] += 1
        elif longest == 3:
            v_counts[3] += 1
        else:
            v_counts[4] += 1

    pi_values = [0.2148, 0.3672, 0.2305, 0.1875]
    chi_sq = sum(
        ((v_counts[k + 1] - num_blocks * pi_values[k]) ** 2) / (num_blocks * pi_values[k])
        for k in range(4)
    )
    p_value = _igamc(1.5, chi_sq / 2)
    return {"v_counts": v_counts, "chi_sq": chi_sq, "p_value": p_value, "pass": p_value >= 0.01}


def cumulative_sums_test(bits: List[int], mode: str = "forward") -> Dict:
    n = len(bits)
    signed = [1 if b == 1 else -1 for b in bits]
    if mode == "backward":
        signed = signed[::-1]

    partial_sums = []
    running = 0
    for s in signed:
        running += s
        partial_sums.append(running)

    z = max(abs(s) for s in partial_sums)

    total = 0.0
    start = int((-n / z + 1) / 4)
    end = int((n / z - 1) / 4)
    for k in range(start, end + 1):
        total += (
            _norm_cdf(((4 * k + 1) * z) / math.sqrt(n))
            - _norm_cdf(((4 * k - 1) * z) / math.sqrt(n))
        )
    p_value = 1 - total if total <= 1 else 0.0
    p_value = max(0.0, min(1.0, p_value))

    return {"z_max": z, "p_value": p_value, "pass": p_value >= 0.01}


def run_all_tests(bits: List[int]) -> Dict:
    return {
        "monobit": monobit_frequency(bits),
        "block_frequency": block_frequency_test(bits),
        "runs": runs_test(bits),
        "longest_run": longest_run_test(bits),
        "cumulative_sums_forward": cumulative_sums_test(bits, mode="forward"),
    }


# ---------- helper math functions ----------

def _longest_run_of_ones(block: List[int]) -> int:
    longest = current = 0
    for bit in block:
        current = current + 1 if bit == 1 else 0
        longest = max(longest, current)
    return longest


def _norm_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _igamc(a: float, x: float) -> float:
    """Regularized upper incomplete gamma function Q(a, x), used for chi-square p-values."""
    if x < 0 or a <= 0:
        return 0.0
    if x == 0:
        return 1.0
    if x < a + 1:
        return 1.0 - _igam_series(a, x)
    return _igam_continued_fraction(a, x)


def _igam_series(a: float, x: float) -> float:
    ap = a
    total = 1.0 / a
    delta = total
    for _ in range(200):
        ap += 1
        delta *= x / ap
        total += delta
        if abs(delta) < abs(total) * 1e-12:
            break
    return total * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _igam_continued_fraction(a: float, x: float) -> float:
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-12:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


if __name__ == "__main__":
    import random

    random.seed(1)
    sample_bits = [random.randint(0, 1) for _ in range(2048)]

    print("=" * 60)
    print("NIST SP800-22 Subset — Test Run (Python random baseline)")
    print("=" * 60)
    results = run_all_tests(sample_bits)
    for name, result in results.items():
        print(f"\n{name}:")
        for k, v in result.items():
            print(f"  {k}: {v}")
