# WeaveGraph — 聊天 Agent

基于 LangChain + LangGraph 的聊天 Agent，支持工具调用、短期/长期记忆与 Web 可视化。实现说明见 [docs/聊天Agent实现说明.md](docs/聊天Agent实现说明.md)。

## 快速开始

1. **环境**：创建并激活虚拟环境，安装依赖：

   ```bash
   pip install -r requirements.txt
   ```

2. **配置**：复制 `.env.example` 为 `.env`，填写 `ZHIPUAI_API_KEY`。详见 [docs/环境配置说明.md](docs/环境配置说明.md)。

3. **阶段一验证**：在项目根目录执行工具验证脚本：

   ```bash
   python scripts/verify_tools.py
   ```

4. **阶段二验证**：需配置 `.env` 中的 `ZHIPUAI_API_KEY` 后，执行 Agent 图端到端测试：

   ```bash
   python scripts/test_agent_graph.py
   ```

5. **阶段三验证**：短期记忆多轮对话（同上需 API Key）：

   ```bash
   python scripts/test_short_memory.py
   ```

6. **阶段四验证**：长期记忆跨会话（同上需 API Key，调用时传入 `thread_id`）：

   ```bash
   python scripts/test_long_memory.py
   ```

7. **阶段六：启动 Web 界面**（需先配置 API Key；请在项目根目录执行）：

   ```bash
   uvicorn api.main:app --reload --host 0.0.0.0
   ```
   或：`python scripts/run_web.py`  
   浏览器访问 http://127.0.0.1:8000 。可选在页头填写「会话 ID」以启用长期记忆。

## 项目结构（阶段一～六）

```
WeaveGraph/
├── api/
│   ├── main.py                # FastAPI 应用，/ 与 /api/chat
│   ├── chat.py                # 消息序列化与图调用
│   └── schemas.py             # 请求/响应模型
├── config/
│   └── prompts.py             # 阶段五：系统提示常量
├── docs/
│   ├── 聊天Agent实现说明.md   # 分阶段实现说明
│   ├── 环境配置说明.md         # 环境与 API 配置
│   └── 系统提示说明.md         # 系统提示使用位置与修改方式
├── graph/
│   ├── __init__.py            # 导出 create_agent_graph
│   └── agent_graph.py         # Agent 图、短期/长期记忆与 memory_writer 节点
├── memory/
│   ├── __init__.py
│   └── long_term_store.py     # 长期记忆按 thread_id 读写与 JSON 持久化
├── tools/
│   ├── __init__.py            # 导出 ALL_TOOLS 及单个工具
│   ├── search.py              # 网页搜索 (DuckDuckGo)
│   ├── calculator.py          # 简单计算器
│   └── time.py                # 当前日期时间
├── scripts/
│   ├── verify_tools.py        # 工具单独调用验证（阶段一）
│   ├── test_agent_graph.py   # Agent 图端到端测试（阶段二）
│   ├── test_short_memory.py   # 短期记忆多轮对话验证（阶段三）
│   └── test_long_memory.py    # 长期记忆跨会话验证（阶段四）
├── web/
│   └── index.html             # 阶段六：对话 + 工具调用 + 记忆状态展示
├── data/                      # 长期记忆持久化 JSON（可选）
├── .env.example
├── requirements.txt
└── README.md
```

## 阶段产出摘要

- **阶段一**：依赖与配置、`tools/` 工具模块、`scripts/verify_tools.py` 验证。
- **阶段二**：`graph/agent_graph.py` 中 StateGraph（messages 状态、agent 节点 + ToolNode、条件边）、`create_agent_graph()` 编译图；`scripts/test_agent_graph.py` 端到端验证（如“3+5 等于多少”“现在几点”）。
- **阶段三**：短期记忆：agent 节点内仅将最近 `SHORT_MEMORY_WINDOW`（默认 20）条消息传入 LLM，图状态仍保留全部消息；`scripts/test_short_memory.py` 多轮对话验证（“我叫小明” → “我叫什么” → 应回答“小明”）。
- **阶段四**：长期记忆：状态增加可选 `thread_id`；`memory/long_term_store` 按 thread_id 读写并持久化到 `data/long_term_memory.json`；agent 前注入长期记忆到系统提示，agent 后根据「记住/我的偏好是/请记住」等触发词写入 `memory_writer` 节点；`scripts/test_long_memory.py` 跨会话验证（会话 1 “记住我喜欢喝咖啡” → 会话 2 “我喜欢喝什么？” → 应回答“咖啡”）。
- **阶段五**：系统提示：`config/prompts.py` 中 `SYSTEM_PROMPT`，在 `graph/agent_graph.py` 的 `_build_messages_with_memory()` 中与长期记忆块一并传入 LLM。详见 [docs/系统提示说明.md](docs/系统提示说明.md)。
- **阶段六**：可视化：FastAPI `api/main.py` 提供 `GET /`（前端）与 `POST /api/chat`（请求体：`messages`、可选 `thread_id`；响应：`messages`、`tool_calls_detail`、`short_term_count`、`long_term_count`、`long_term_preview`）。前端 `web/index.html` 展示对话列表、可折叠工具调用、短期/长期记忆条数与长期记忆预览；通过会话 ID 切换用户/会话。
