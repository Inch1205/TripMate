"""使用 DeepSeek 对初版行程进行可行性复核和优化。"""

import requests

from planner_agent import TripPlannerAgent


class ItineraryReviewAgent:
    """复核预算、节奏和用户要求，并输出修订后的行程。"""

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or TripPlannerAgent().api_key

    def review(self, request: dict, budget_plan: dict, draft: str) -> str:
        if not self.api_key:
            raise ValueError("没有读取到 DeepSeek API Key。请检查项目根目录的 .env 文件。")

        prompt = (
            "你是 TripMate 的行程审查与优化 Agent。请先检查初稿是否符合天数、"
            "人均预算、出行人数、偏好和特殊要求，再直接输出优化后的完整行程。"
            "减少折返，避免每天安排过满，保留休息时间；餐饮和交通建议要具体可执行。"
            "不要声称未核实的票价、营业时间或交通时长是事实。用简体中文，"
            "最后附上‘优化说明’，列出你调整的重点。\n\n"
            f"用户需求：{request}\n"
            f"预算拆分：{budget_plan}\n"
            f"规划 Agent 初稿：\n{draft}"
        )
        try:
            response = requests.post(
                TripPlannerAgent.API_URL,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": TripPlannerAgent.MODEL,
                    "thinking": {"type": "disabled"},
                    "messages": [
                        {"role": "system", "content": "你是严谨的旅行行程审查 Agent。只基于给定需求和初稿进行优化。"},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.4,
                    "max_tokens": 3500,
                },
                timeout=90,
            )
            response.raise_for_status()
            payload = response.json()
            choice = payload["choices"][0]
            content = choice.get("message", {}).get("content")
            if content is None:
                content = ""
            if isinstance(content, str):
                result = content.strip()
            else:
                result = str(content).strip()
            if not result:
                finish_reason = choice.get("finish_reason", "未知")
                usage = payload.get("usage", {})
                raise RuntimeError(
                    "DeepSeek 审查 Agent 返回空正文 "
                    f"(finish_reason={finish_reason}, usage={usage})。"
                    "已关闭思考模式；请检查模型响应或稍后重试。"
                )
            return result
        except requests.Timeout as exc:
            raise RuntimeError("行程审查请求超时，请稍后重试。") from exc
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                raise RuntimeError("DeepSeek API Key 无效，请检查 .env 中的密钥。") from exc
            raise RuntimeError("DeepSeek 行程审查接口出错，请稍后重试。") from exc
        except requests.RequestException as exc:
            raise RuntimeError(f"无法连接 DeepSeek 行程审查服务：{exc}") from exc
