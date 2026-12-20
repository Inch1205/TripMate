"""旅行规划工作流：预算工具 → 规划 Agent → 审查 Agent → 结果评估。"""

from budget_agent import BudgetAgent
from planner_agent import TripPlannerAgent
from review_agent import ItineraryReviewAgent
from meituan_agent import MeituanTravelAgent


def evaluate_itinerary(request: dict, text: str) -> dict:
    """对模型结果做可复现的完整性检查，不声称验证事实正确性。"""
    checks = {
        "目的地已提及": request["destination"].casefold() in text.casefold(),
        "有逐日安排": any(token in text for token in ("第 1 天", "第1天", "Day 1", "第一天")),
        "包含餐饮建议": any(token in text for token in ("餐", "美食", "早餐", "午餐", "晚餐")),
        "包含交通建议": any(token in text for token in ("交通", "地铁", "公交", "打车", "步行")),
        "包含优化说明": "优化说明" in text or "调整" in text,
    }
    passed = sum(checks.values())
    return {"checks": checks, "score": round(passed / len(checks) * 100),
            "passed": passed, "total": len(checks)}


def run_trip_workflow(request: dict, search_meituan: bool = False) -> dict:
    """编排 Agent 和工具，保留各阶段输出供 UI 展示和评价。"""
    budget = BudgetAgent().estimate(request)  # 本地工具调用
    draft = TripPlannerAgent().plan(request, budget)
    final = ItineraryReviewAgent().review(request, budget, draft)
    evaluation = evaluate_itinerary(request, final)
    meituan_result = None
    meituan_error = None
    if search_meituan:
        try:
            meituan_result = MeituanTravelAgent().search(request)
        except Exception as error:
            meituan_error = f"{type(error).__name__}: {error}"
    return {"budget": budget, "draft": draft, "final": final,
            "evaluation": evaluation,
            "meituan_result": meituan_result, "meituan_error": meituan_error,
            "handoff": ["预算估算 → 规划 Agent", "规划初稿 → 审查 Agent", "优化结果 → 评价器"]}
