"""
scheduler.py

Module 3: Adaptive Rule Scheduler

Maps a feature vector (from arithmetic_features.py) onto a choice of
CA rule (from rule_library.py). This is the "adaptive" component: the
rule used to evolve the CA at each step depends on the arithmetic
value that produced that step, rather than being fixed in advance.
"""

from typing import Dict, List

from rule_library import RuleLibrary


class AdaptiveRuleScheduler:
    """
    Selects a CA rule for each step based on arithmetic features.

    Strategy:
      1. Use mod11 to index into the rule library (base selection).
      2. If bit_transitions is high but the base rule is Class I
         (fixed point / boring), swap to a Class IV rule instead.
      3. If the value is Odd, bias the choice toward Class III
         (chaotic) rules, indexed by digit_sum.
    """

    def __init__(self, rule_library: RuleLibrary = None):
        self.library = rule_library or RuleLibrary()
        self.rules = self.library.all_rules()

    def select_rule(self, features: Dict) -> int:
        base_index = features["mod11"] % len(self.rules)
        candidate = self.rules[base_index]

        if features["bit_transitions"] > 4:
            meta = self.library.RULES[candidate]
            if meta["class"] == "I":
                class_iv = self.library.get_rules_by_class("IV")
                candidate = class_iv[0] if class_iv else candidate

        if features["parity"] == "Odd":
            class_iii = self.library.get_rules_by_class("III")
            if class_iii:
                idx = features["digit_sum"] % len(class_iii)
                candidate = class_iii[idx]

        return candidate

    def select_rule_sequence(self, feature_vectors: List[Dict]) -> List[int]:
        return [self.select_rule(f) for f in feature_vectors]


if __name__ == "__main__":
    from arithmetic_features import ArithmeticFeatureExtractor

    extractor = ArithmeticFeatureExtractor()
    scheduler = AdaptiveRuleScheduler()

    print("=" * 60)
    print("Adaptive Rule Scheduler — Test Run")
    print("=" * 60)
    for value in [2378, 91, 4096, 777]:
        features = extractor.extract_features(value)
        rule = scheduler.select_rule(features)
        print(f"value={value:6} -> rule={rule}")
