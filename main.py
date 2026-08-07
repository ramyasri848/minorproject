"""
main.py

Entry point for the KnuthCA_PRNG project. Runs the full pipeline
with the default configuration and saves diagnostic plots.
"""

from config import DEFAULT_CONFIG
from experiments import run_experiment


def main():
    run_experiment(
        seed=DEFAULT_CONFIG.seed,
        ca_width=DEFAULT_CONFIG.ca_width,
        num_bits=DEFAULT_CONFIG.num_bits,
        extraction_method=DEFAULT_CONFIG.extraction_method,
        save_plots=True,
    )


if __name__ == "__main__":
    main()
