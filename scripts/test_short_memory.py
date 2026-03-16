"""
阶段三：短期记忆多轮对话验证。
在项目根目录执行: python scripts/test_short_memory.py
验证：先问「我叫小明」，再问「我叫什么」，助手应基于短期记忆回答「小明」。
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

from langchain_core.messages import HumanMessage

from graph.agent_graph import create_agent_graph, SHORT_MEMORY_WINDOW


def main() -> None:
    print("=" * 60)
    print("阶段三 - 短期记忆多轮对话测试")
    print("=" * 60)
    print(f"短期记忆窗口: 最近 {SHORT_MEMORY_WINDOW} 条消息")
    print()

    graph = create_agent_graph()

    # 第一轮：用户说「我叫小明」
    print("[1] 用户: 我叫小明")
    result1 = graph.invoke({"messages": [HumanMessage(content="我叫小明")]})
    messages_so_far = result1["messages"]
    last1 = messages_so_far[-1]
    content1 = getattr(last1, "content", str(last1)) or ""
    print(f"    助手: {content1[:150]}...")
    print()

    # 第二轮：在同一会话中问「我叫什么」（传入上一轮完整历史）
    print("[2] 用户: 我叫什么？")
    result2 = graph.invoke({
        "messages": messages_so_far + [HumanMessage(content="我叫什么？")]
    })
    messages_final = result2["messages"]
    last2 = messages_final[-1]
    content2 = getattr(last2, "content", str(last2)) or ""
    print(f"    助手: {content2[:200]}...")

    # 验证：回复中应包含「小明」（基于短期记忆）
    assert "小明" in content2, (
        f"短期记忆验证失败：期望回复中包含「小明」，实际: {content2[:100]}..."
    )
    print()
    print("    短期记忆验证通过：助手正确依据上文回答了「小明」。")

    print()
    print("=" * 60)
    print("阶段三测试完成.")
    print("=" * 60)


if __name__ == "__main__":
    main()
