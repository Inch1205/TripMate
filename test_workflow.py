import unittest

from budget_agent import BudgetAgent
from workflow import evaluate_itinerary


class WorkflowEvaluationTests(unittest.TestCase):
    def test_budget_categories_add_up(self):
        result = BudgetAgent().estimate({"budget": 5000, "people": 2, "days": 5})
        self.assertEqual(result["total"], 10000)
        self.assertEqual(sum(result["categories"].values()), result["total"])

    def test_complete_itinerary_scores_all_checks(self):
        text = "杭州 第1天 早餐 地铁 优化说明：减少折返"
        result = evaluate_itinerary({"destination": "杭州"}, text)
        self.assertEqual(result["score"], 100)

    def test_missing_items_are_reported(self):
        result = evaluate_itinerary({"destination": "杭州"}, "随便逛逛")
        self.assertEqual(result["score"], 20)
        self.assertFalse(result["checks"]["包含交通建议"])


if __name__ == "__main__":
    unittest.main()
