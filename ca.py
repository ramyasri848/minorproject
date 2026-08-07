"""
ca.py

Module 5 & 6: Uniform and Spatially Non-Uniform Cellular Automata

Implements 1D binary elementary cellular automata:
  - UniformCA:    the same rule applies to every cell, every step.
  - NonUniformCA: the rule can change across time steps (driven by
                  the Adaptive Rule Scheduler), giving a temporally
                  non-uniform CA.
"""

from typing import List, Optional

from rule_library import RuleLibrary


def _apply_rule(left: str, center: str, right: str, lookup: dict) -> str:
    neighborhood = left + center + right
    return lookup[neighborhood]


class UniformCA:
    """Elementary CA where every cell uses the same fixed rule at every step."""

    def __init__(self, width: int, rule_number: int, seed_state: Optional[List[int]] = None):
        self.width = width
        self.rule_number = rule_number
        self.lookup = RuleLibrary.rule_to_lookup_table(rule_number)

        if seed_state is None:
            self.state = [0] * width
            self.state[width // 2] = 1
        else:
            self.state = list(seed_state)

        self.history: List[List[int]] = [list(self.state)]

    def step(self) -> List[int]:
        new_state = [0] * self.width
        for i in range(self.width):
            left = self.state[(i - 1) % self.width]
            center = self.state[i]
            right = self.state[(i + 1) % self.width]
            new_state[i] = int(_apply_rule(str(left), str(center), str(right), self.lookup))
        self.state = new_state
        self.history.append(list(self.state))
        return self.state

    def run(self, steps: int) -> List[List[int]]:
        for _ in range(steps):
            self.step()
        return self.history


class NonUniformCA:
    """
    Elementary CA whose rule can change at every time step, driven
    externally (e.g. by the Adaptive Rule Scheduler). All cells share
    the same rule within a given step, but the rule itself can vary
    from one step to the next, so the CA's behaviour is non-uniform
    across time.
    """

    def __init__(self, width: int, seed_state: Optional[List[int]] = None):
        self.width = width

        if seed_state is None:
            self.state = [0] * width
            self.state[width // 2] = 1
        else:
            self.state = list(seed_state)

        self.history: List[List[int]] = [list(self.state)]
        self.rule_history: List[int] = []

    def step(self, rule_number: int) -> List[int]:
        lookup = RuleLibrary.rule_to_lookup_table(rule_number)
        new_state = [0] * self.width
        for i in range(self.width):
            left = self.state[(i - 1) % self.width]
            center = self.state[i]
            right = self.state[(i + 1) % self.width]
            new_state[i] = int(_apply_rule(str(left), str(center), str(right), lookup))
        self.state = new_state
        self.history.append(list(self.state))
        self.rule_history.append(rule_number)
        return self.state

    def run_with_rules(self, rule_sequence: List[int]) -> List[List[int]]:
        for rule_number in rule_sequence:
            self.step(rule_number)
        return self.history


if __name__ == "__main__":
    print("=" * 60)
    print("Uniform CA — Rule 30, width 31, 15 steps")
    print("=" * 60)
    ca = UniformCA(width=31, rule_number=30)
    ca.run(15)
    for row in ca.history:
        print("".join(str(c) for c in row))
