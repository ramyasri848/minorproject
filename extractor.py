"""
extractor.py

Module 7: Bit Extraction

Extracts a pseudo-random bitstream from CA evolution history using
several selectable extraction methods.
"""

from typing import List


class BitExtractor:
    """Extracts bits from CA space-time history."""

    VALID_METHODS = {"center_column", "xor_fold", "column_xor", "majority"}

    def __init__(self, method: str = "center_column"):
        if method not in self.VALID_METHODS:
            raise ValueError(f"Unknown method '{method}'. Choose from {self.VALID_METHODS}")
        self.method = method

    def extract(self, history: List[List[int]]) -> List[int]:
        if self.method == "center_column":
            return self._center_column(history)
        if self.method == "xor_fold":
            return self._xor_fold(history)
        if self.method == "column_xor":
            return self._column_xor(history)
        if self.method == "majority":
            return self._majority(history)
        raise ValueError("Unreachable")

    @staticmethod
    def _center_column(history: List[List[int]]) -> List[int]:
        """Takes the center cell's value at every time step (classic Wolfram RNG method)."""
        width = len(history[0])
        center = width // 2
        return [row[center] for row in history]

    @staticmethod
    def _xor_fold(history: List[List[int]]) -> List[int]:
        """XORs the two halves of each row, then reduces to one bit per row."""
        bits = []
        for row in history:
            half = len(row) // 2
            left, right = row[:half], row[half:half * 2]
            folded = [a ^ b for a, b in zip(left, right)]
            bits.append(sum(folded) % 2)
        return bits

    @staticmethod
    def _column_xor(history: List[List[int]]) -> List[int]:
        """XORs all cells in a row together to produce one bit per row."""
        bits = []
        for row in history:
            parity = 0
            for cell in row:
                parity ^= cell
            bits.append(parity)
        return bits

    @staticmethod
    def _majority(history: List[List[int]]) -> List[int]:
        """Majority vote of all cells in a row, one bit per row."""
        bits = []
        for row in history:
            ones = sum(row)
            bits.append(1 if ones > len(row) / 2 else 0)
        return bits


if __name__ == "__main__":
    from ca import UniformCA

    ca = UniformCA(width=63, rule_number=30)
    ca.run(200)

    extractor = BitExtractor(method="center_column")
    bits = extractor.extract(ca.history)
    print("Extracted bits (first 64):", "".join(str(b) for b in bits[:64]))
