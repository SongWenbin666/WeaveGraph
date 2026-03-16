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

## 项目结构（阶段一）

```
WeaveGraph/
├── docs/
│   ├── 聊天Agent实现说明.md   # 分阶段实现说明
│   └── 环境配置说明.md         # 环境与 API 配置
├── tools/
│   ├── __init__.py            # 导出 ALL_TOOLS 及单个工具
│   ├── search.py              # 网页搜索 (DuckDuckGo)
│   ├── calculator.py          # 简单计算器
│   └── time.py                # 当前日期时间
├── scripts/
│   └── verify_tools.py        # 工具单独调用验证
├── .env.example
├── requirements.txt
└── README.md
```

## 阶段一产出

- 依赖与配置：`requirements.txt`、`.env.example`、`docs/环境配置说明.md`
- 工具模块：`tools/` 下 `web_search`、`get_current_time`、`calculator`，通过 `tools.ALL_TOOLS` 统一导出并便于扩展
- 验证：`python scripts/verify_tools.py` 可验证各工具独立调用是否正常
