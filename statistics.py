"""
statistics.py

Module 9a: Basic Statistical Tests

Lightweight randomness diagnostics: monobit frequency, runs test,
Shannon entropy, and serial (lag-k) correlation. These complement the
more rigorous NIST SP800-22 subset implemented in nist.py.
"""

import math
from typing import Dict, List


def monobit_frequency(bits: List[int]) -> Dict:
    """
    Checks that the proportion of 0s and 1s is close to 1/2, using the
    standard NIST-style frequency (monobit) test statistic.
    """
    n = len(bits)
    s = sum(1 if b == 1 else -1 for b in bits)
    s_obs = abs(s) / math.sqrt(n)
    p_value = math.erfc(s_obs / math.sqrt(2))
    return {
        "ones": bits.count(1),
        "zeros": bits.count(0),
        "proportion_ones": bits.count(1) / n,
        "s_obs": s_obs,
        "p_value": p_value,
        "pass": p_value >= 0.01,
    }


def runs_test(bits: List[int]) -> Dict:
    """
    Tests whether the number of runs (maximal sequences of identical
    consecutive bits) is consistent with a random sequence.
    """
    n = len(bits)
    pi = bits.count(1) / n

    if abs(pi - 0.5) >= (2 / math.sqrt(n)):
        return {"p_value": 0.0, "pass": False, "reason": "Frequency test prerequisite failed"}

    v_obs = 1
    for i in range(1, n):
        if bits[i] != bits[i - 1]:
            v_obs += 1

    numerator = abs(v_obs - 2 * n * pi * (1 - pi))
    denominator = 2 * math.sqrt(2 * n) * pi * (1 - pi)
    p_value = math.erfc(numerator / denominator) if denominator != 0 else 0.0

    return {"v_obs": v_obs, "p_value": p_value, "pass": p_value >= 0.01}


def shannon_entropy(bits: List[int]) -> float:
    """Shannon entropy in bits per symbol (max = 1.0 for a fair binary source)."""
    n = len(bits)
    p1 = bits.count(1) / n
    p0 = 1 - p1
    entropy = 0.0
    for p in (p0, p1):
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


def serial_correlation(bits: List[int], lag: int = 1) -> float:
    """Lag-k autocorrelation coefficient of the bitstream (mapped to +-1 values)."""
    n = len(bits)
    signed = [1 if b == 1 else -1 for b in bits]
    mean = sum(signed) / n
    numerator = sum((signed[i] - mean) * (signed[i - lag] - mean) for i in range(lag, n))
    denominator = sum((x - mean) ** 2 for x in signed)
    return numerator / denominator if denominator != 0 else 0.0


def summary_report(bits: List[int]) -> Dict:
    return {
        "length": len(bits),
        "monobit": monobit_frequency(bits),
        "runs": runs_test(bits),
        "entropy": shannon_entropy(bits),
        "serial_correlation_lag1": serial_correlation(bits, lag=1),
    }


if __name__ == "__main__":
    import random

    random.seed(0)
    sample_bits = [random.randint(0, 1) for _ in range(1000)]

    print("=" * 60)
    print("Basic Statistical Tests — Test Run (Python random baseline)")
    print("=" * 60)
    report = summary_report(sample_bits)
    for k, v in report.items():
        print(f"{k}: {v}")
