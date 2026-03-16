"""
Agent 工具模块：统一导出所有工具，便于 LangGraph 绑定与后续扩展。
"""

from tools.calculator import calculator
from tools.search import web_search
from tools.time import get_current_time

# 当前所有工具列表，供 Agent 图 bind_tools 使用
# 后续新增工具在此列表中追加即可
ALL_TOOLS = [
    web_search,
    get_current_time,
    calculator,
]

__all__ = [
    "ALL_TOOLS",
    "web_search",
    "get_current_time",
    "calculator",
]
