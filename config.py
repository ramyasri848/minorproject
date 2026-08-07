"""
config.py

Global configuration for the KnuthCA_PRNG project.
"""

from dataclasses import dataclass


@dataclass
class Config:
    seed: int = 42
    ca_width: int = 127
    num_bits: int = 4096
    extraction_method: str = "center_column"
    modulus: int = 2 ** 32


DEFAULT_CONFIG = Config()
