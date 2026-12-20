# TripMate｜AI 智能旅行规划助手

一个基于 Streamlit 和 DeepSeek 的旅行规划课程项目。当前版本包含 DeepSeek 行程规划 Agent、DeepSeek 行程审查 Agent，以及按固定比例估算预算的 Python Agent。

## 本地运行

需要安装 Python 3.10 或更新版本。

```powershell
python -m pip install -r requirements.txt
```

复制 `.env.example` 为 `.env`，在 `.env` 中填入自己的 DeepSeek API Key：

```text
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
```

启动网页：

```powershell
python -m streamlit run app.py
```

浏览器访问 <http://localhost:8501>。

## 安全提示

不要把 `.env`、API Key 或其他密钥提交到 Git 仓库。`.gitignore` 已忽略 `.env`。团队成员应使用自己的 API Key。

## 项目文件

- `app.py`：Streamlit 网页和 Agent 调度
- `planner_agent.py`：调用 DeepSeek 生成行程
- `budget_agent.py`：预算分类和估算
- `review_agent.py`：复核并优化行程草案
- `meituan_agent.py`：通过美团旅行助手 CLI 查询机票和酒店价格
- `requirements.txt`：Python 依赖
- `.env.example`：环境变量模板
