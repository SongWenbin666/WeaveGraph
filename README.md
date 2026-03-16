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

## 项目结构（阶段一～三）

```
WeaveGraph/
├── docs/
│   ├── 聊天Agent实现说明.md   # 分阶段实现说明
│   └── 环境配置说明.md         # 环境与 API 配置
├── graph/
│   ├── __init__.py            # 导出 create_agent_graph
│   └── agent_graph.py         # LangGraph 状态、agent/tools 节点与边
├── tools/
│   ├── __init__.py            # 导出 ALL_TOOLS 及单个工具
│   ├── search.py              # 网页搜索 (DuckDuckGo)
│   ├── calculator.py          # 简单计算器
│   └── time.py                # 当前日期时间
├── scripts/
│   ├── verify_tools.py        # 工具单独调用验证（阶段一）
│   ├── test_agent_graph.py   # Agent 图端到端测试（阶段二）
│   └── test_short_memory.py   # 短期记忆多轮对话验证（阶段三）
├── .env.example
├── requirements.txt
└── README.md
```

## 阶段产出摘要

- **阶段一**：依赖与配置、`tools/` 工具模块、`scripts/verify_tools.py` 验证。
- **阶段二**：`graph/agent_graph.py` 中 StateGraph（messages 状态、agent 节点 + ToolNode、条件边）、`create_agent_graph()` 编译图；`scripts/test_agent_graph.py` 端到端验证（如“3+5 等于多少”“现在几点”）。
- **阶段三**：短期记忆：agent 节点内仅将最近 `SHORT_MEMORY_WINDOW`（默认 20）条消息传入 LLM，图状态仍保留全部消息；`scripts/test_short_memory.py` 多轮对话验证（“我叫小明” → “我叫什么” → 应回答“小明”）。
