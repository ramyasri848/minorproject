"""
visualization.py

Module 10a: Visualization

Publication-quality plots for the KnuthCA_PRNG pipeline:
  - CA space-time diagram
  - Bit distribution histogram
  - Autocorrelation plot
  - Rule usage over time
"""

from typing import List

import matplotlib.pyplot as plt
import numpy as np


def plot_ca_spacetime(history: List[List[int]], title: str = "CA Space-Time Diagram",
                       save_path: str = None):
    array = np.array(history)
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.imshow(array, cmap="binary", interpolation="nearest", aspect="auto")
    ax.set_xlabel("Cell index")
    ax.set_ylabel("Time step")
    ax.set_title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig


def plot_bit_distribution(bits: List[int], title: str = "Bit Value Distribution",
                           save_path: str = None):
    fig, ax = plt.subplots(figsize=(5, 4))
    counts = [bits.count(0), bits.count(1)]
    ax.bar(["0", "1"], counts, color=["#4C72B0", "#DD8452"])
    ax.set_ylabel("Count")
    ax.set_title(title)
    for i, c in enumerate(counts):
        ax.text(i, c, str(c), ha="center", va="bottom")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig


def plot_autocorrelation(bits: List[int], max_lag: int = 50,
                          title: str = "Autocorrelation", save_path: str = None):
    from statistics import serial_correlation

    lags = list(range(1, max_lag + 1))
    values = [serial_correlation(bits, lag=lag) for lag in lags]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.stem(lags, values)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Lag")
    ax.set_ylabel("Correlation coefficient")
    ax.set_title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig


def plot_rule_usage(rule_sequence: List[int], title: str = "CA Rule Usage Over Time",
                     save_path: str = None):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(rule_sequence, marker="o", markersize=2, linewidth=0.8)
    ax.set_xlabel("Step")
    ax.set_ylabel("Rule number")
    ax.set_title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig


if __name__ == "__main__":
    from prng import KnuthCA_PRNG

    prng = KnuthCA_PRNG(seed=7, ca_width=101)
    bits = prng.generate_bits(300)

    plot_ca_spacetime(prng.ca.history, save_path="ca_spacetime.png")
    plot_bit_distribution(bits, save_path="bit_distribution.png")
    plot_autocorrelation(bits, save_path="autocorrelation.png")
    plot_rule_usage(prng.rule_sequence, save_path="rule_usage.png")
    print("Saved 4 plots to current directory.")
