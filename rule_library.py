"""
rule_library.py

Module 4: Rule Library

A curated set of 10 elementary cellular automaton (Wolfram) rules,
chosen to span a range of behavioural classes:
    Class I   - fixed point (dies out)
    Class II  - periodic / repetitive
    Class III - chaotic
    Class IV  - complex / edge-of-chaos
"""

from typing import Dict, List


class RuleLibrary:
    """Curated library of elementary CA rules with metadata."""

    RULES: Dict[int, Dict] = {
        30:  {"class": "III", "desc": "Chaotic, used in Wolfram's RNG"},
        45:  {"class": "III", "desc": "Chaotic"},
        60:  {"class": "II",  "desc": "Additive / Pascal's triangle mod 2"},
        90:  {"class": "II",  "desc": "Sierpinski triangle, additive"},
        105: {"class": "II",  "desc": "Additive, periodic"},
        110: {"class": "IV",  "desc": "Turing complete, edge-of-chaos"},
        150: {"class": "II",  "desc": "Additive, linear"},
        165: {"class": "III", "desc": "Chaotic"},
        180: {"class": "III", "desc": "Chaotic variant"},
        225: {"class": "I",   "desc": "Fixed point / simple"},
    }

    def __init__(self):
        self.rule_numbers: List[int] = list(self.RULES.keys())

    def get_rules_by_class(self, ca_class: str) -> List[int]:
        return [r for r, meta in self.RULES.items() if meta["class"] == ca_class]

    def get_description(self, rule_number: int) -> str:
        return self.RULES.get(rule_number, {}).get("desc", "Unknown rule")

    def all_rules(self) -> List[int]:
        return self.rule_numbers

    @staticmethod
    def rule_to_lookup_table(rule_number: int) -> Dict[str, str]:
        """
        Converts a Wolfram rule number (0-255) into its 3-bit
        neighborhood -> next-state lookup table.
        """
        binary = format(rule_number, "08b")
        neighborhoods = ["111", "110", "101", "100", "011", "010", "001", "000"]
        return {n: b for n, b in zip(neighborhoods, binary)}


if __name__ == "__main__":
    lib = RuleLibrary()
    print("Available rules:", lib.all_rules())
    print("Rule 110 lookup table:", lib.rule_to_lookup_table(110))
    print("Class III rules:", lib.get_rules_by_class("III"))
