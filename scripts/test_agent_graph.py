"""
阶段二：Agent 图端到端测试。
在项目根目录执行: python scripts/test_agent_graph.py
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

from langchain_core.messages import HumanMessage

from graph.agent_graph import create_agent_graph


def main() -> None:
    print("=" * 60)
    print("阶段二 - Agent 图端到端测试")
    print("=" * 60)

    graph = create_agent_graph()

    # 测试 1：计算
    print("\n[1] 用户: 3+5 等于多少")
    result = graph.invoke({"messages": [HumanMessage(content="3+5 等于多少")]})
    messages = result["messages"]
    last = messages[-1]
    print(f"    助手最后一条: {getattr(last, 'content', last)[:200]}")
    tool_calls_used = any(
        getattr(m, "tool_calls", None) for m in messages if hasattr(m, "tool_calls")
    )
    print(f"    是否调用工具: {bool(tool_calls_used)}")
    assert any("8" in (getattr(m, "content", "") or "") for m in messages), "应得到 8 或类似结果"
    print("    通过.")

    # 测试 2：当前时间
    print("\n[2] 用户: 现在几点")
    result = graph.invoke({"messages": [HumanMessage(content="现在几点")]})
    messages = result["messages"]
    last = messages[-1]
    content = getattr(last, "content", str(last))
    print(f"    助手最后一条: {content[:200]}...")
    assert ":" in content or "时间" in content or "点" in content, "应包含时间信息"
    print("    通过.")

    print("\n" + "=" * 60)
    print("阶段二测试完成.")
    print("=" * 60)


if __name__ == "__main__":
    main()
