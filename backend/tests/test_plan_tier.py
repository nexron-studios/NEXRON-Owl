from __future__ import annotations

import unittest

from app.providers.claude_api import tier_of


class PlanTierTests(unittest.TestCase):
    def test_max_20x_rate_limit_tier_is_max20(self) -> None:
        self.assertEqual(tier_of("max", "default_claude_max_20x"), "max20")

    def test_max_5x_rate_limit_tier_is_max5(self) -> None:
        self.assertEqual(tier_of("max", "default_claude_max_5x"), "max5")

    def test_pro_plan_is_pro(self) -> None:
        self.assertEqual(tier_of("pro", "default_claude_ai"), "pro")

    def test_max_without_a_known_tier_stays_unknown(self) -> None:
        self.assertIsNone(tier_of("max", None))
        self.assertIsNone(tier_of("max", "default_claude_max_99x"))


if __name__ == "__main__":
    unittest.main()
