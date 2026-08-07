"""
prng.py

Module 8: PRNG Engine

Ties together the arithmetic grammar, feature extractor, adaptive
scheduler, non-uniform CA, and bit extractor into a single
pseudo-random number generator pipeline:

    seed
      -> ArithmeticGrammar          (sequence of arithmetic values)
      -> ArithmeticFeatureExtractor (feature vector per value)
      -> AdaptiveRuleScheduler      (CA rule per step)
      -> NonUniformCA               (evolves according to rule sequence)
      -> BitExtractor               (final bitstream)
"""

from typing import List

from arithmetic import ArithmeticGrammar
from arithmetic_features import ArithmeticFeatureExtractor
from scheduler import AdaptiveRuleScheduler
from ca import NonUniformCA
from extractor import BitExtractor


class KnuthCA_PRNG:
    """End-to-end adaptive-CA pseudo-random number generator."""

    def __init__(self, seed: int, ca_width: int = 127,
                 extraction_method: str = "center_column"):
        self.seed = seed
        self.ca_width = ca_width

        self.grammar = ArithmeticGrammar(seed=seed)
        self.feature_extractor = ArithmeticFeatureExtractor()
        self.scheduler = AdaptiveRuleScheduler()
        self.ca = NonUniformCA(width=ca_width)
        self.bit_extractor = BitExtractor(method=extraction_method)

        self.arithmetic_values: List[int] = []
        self.feature_vectors: List[dict] = []
        self.rule_sequence: List[int] = []

    def generate_bits(self, num_steps: int) -> List[int]:
        """Runs the full pipeline for num_steps CA generations."""
        self.arithmetic_values = self.grammar.generate(num_steps)
        self.feature_vectors = [
            self.feature_extractor.extract_features(v) for v in self.arithmetic_values
        ]
        self.rule_sequence = self.scheduler.select_rule_sequence(self.feature_vectors)
        self.ca.run_with_rules(self.rule_sequence)
        return self.bit_extractor.extract(self.ca.history)

    def generate_bytes(self, num_bytes: int) -> bytes:
        """Generates enough bits for num_bytes bytes and packs them big-endian."""
        num_bits = num_bytes * 8
        # +1 because history[0] is the initial (pre-evolution) row, which we drop
        bits = self.generate_bits(num_bits + 1)[1:1 + num_bits]

        out = bytearray()
        for i in range(0, len(bits), 8):
            byte_bits = bits[i:i + 8]
            if len(byte_bits) < 8:
                byte_bits += [0] * (8 - len(byte_bits))
            value = 0
            for bit in byte_bits:
                value = (value << 1) | bit
            out.append(value)
        return bytes(out)

    def generate_int(self, bits_needed: int = 32) -> int:
        """Generates a single integer with the given number of bits."""
        bits = self.generate_bits(bits_needed + 1)[1:1 + bits_needed]
        value = 0
        for bit in bits:
            value = (value << 1) | bit
        return value


if __name__ == "__main__":
    print("=" * 60)
    print("KnuthCA_PRNG — Pipeline Test Run")
    print("=" * 60)

    prng = KnuthCA_PRNG(seed=42, ca_width=127)
    bits = prng.generate_bits(200)
    print("First 64 bits:  ", "".join(str(b) for b in bits[:64]))
    print("Rules used (20):", prng.rule_sequence[:20])

    prng2 = KnuthCA_PRNG(seed=42, ca_width=127)
    random_bytes = prng2.generate_bytes(16)
    print("16 random bytes (hex):", random_bytes.hex())

    prng3 = KnuthCA_PRNG(seed=1, ca_width=127)
    print("Random 32-bit int (seed=1):", prng3.generate_int(32))
