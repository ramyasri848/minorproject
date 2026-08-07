"""
experiments.py

Module 10b: Experiments

Full end-to-end experiment runner: generates a bitstream from
KnuthCA_PRNG, runs the statistical + NIST test suite, and saves
diagnostic plots. This is the script to run for the paper's results
section.
"""

import json

from prng import KnuthCA_PRNG
from statistics import summary_report
from nist import run_all_tests
from visualization import (
    plot_ca_spacetime,
    plot_bit_distribution,
    plot_autocorrelation,
    plot_rule_usage,
)


def run_experiment(seed: int = 42, ca_width: int = 127, num_bits: int = 4096,
                    extraction_method: str = "center_column", save_plots: bool = True):
    print(f"Running experiment: seed={seed}, ca_width={ca_width}, "
          f"num_bits={num_bits}, method={extraction_method}")

    prng = KnuthCA_PRNG(seed=seed, ca_width=ca_width, extraction_method=extraction_method)
    bits = prng.generate_bits(num_bits)

    basic_stats = summary_report(bits)
    nist_results = run_all_tests(bits)

    print("\n--- Basic Statistics ---")
    print(json.dumps(basic_stats, indent=2, default=str))

    print("\n--- NIST SP800-22 Subset ---")
    print(json.dumps(nist_results, indent=2, default=str))

    if save_plots:
        plot_ca_spacetime(prng.ca.history, save_path=f"ca_spacetime_seed{seed}.png")
        plot_bit_distribution(bits, save_path=f"bit_distribution_seed{seed}.png")
        plot_autocorrelation(bits, save_path=f"autocorrelation_seed{seed}.png")
        plot_rule_usage(prng.rule_sequence, save_path=f"rule_usage_seed{seed}.png")
        print("\nSaved diagnostic plots to current directory.")

    return {
        "bits": bits,
        "basic_stats": basic_stats,
        "nist_results": nist_results,
        "rule_sequence": prng.rule_sequence,
    }


def compare_extraction_methods(seed: int = 42, ca_width: int = 127, num_bits: int = 4096):
    """Runs the same seed/config across all extraction methods for comparison."""
    methods = ["center_column", "xor_fold", "column_xor", "majority"]
    results = {}
    for method in methods:
        prng = KnuthCA_PRNG(seed=seed, ca_width=ca_width, extraction_method=method)
        bits = prng.generate_bits(num_bits)
        results[method] = summary_report(bits)

    print("\n--- Extraction Method Comparison (Monobit p-value, Entropy) ---")
    for method, stats in results.items():
        print(f"{method:15}: p_value={stats['monobit']['p_value']:.4f}  "
              f"entropy={stats['entropy']:.4f}")

    return results


if __name__ == "__main__":
    run_experiment(seed=42, ca_width=127, num_bits=4096, save_plots=False)
    compare_extraction_methods(seed=42, ca_width=127, num_bits=4096)
