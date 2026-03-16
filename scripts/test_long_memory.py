"""
阶段四：长期记忆跨会话验证。
在项目根目录执行: python scripts/test_long_memory.py
验证：会话 1 用户说「记住我喜欢喝咖啡」；会话 2（同一 thread_id）问「我喜欢喝什么」，助手应基于长期记忆回答「咖啡」。
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

from langchain_core.messages import HumanMessage

from graph.agent_graph import create_agent_graph
from memory.long_term_store import get_long_term_memories

# 测试用 thread_id（同一 thread_id 模拟同一用户跨会话）
THREAD_ID = "test_long_memory_user"


def main() -> None:
    print("=" * 60)
    print("阶段四 - 长期记忆跨会话测试")
    print("=" * 60)
    print(f"thread_id: {THREAD_ID}")
    print()

    graph = create_agent_graph()

    # 会话 1：用户说「记住我喜欢喝咖啡」
    print("[会话 1] 用户: 记住我喜欢喝咖啡")
    result1 = graph.invoke({
        "messages": [HumanMessage(content="记住我喜欢喝咖啡")],
        "thread_id": THREAD_ID,
    })
    messages1 = result1.get("messages") or []
    last1 = messages1[-1] if messages1 else None
    content1 = getattr(last1, "content", str(last1)) if last1 else ""
    print(f"        助手: {content1[:120]}...")
    memories_after_1 = get_long_term_memories(THREAD_ID)
    print(f"        当前长期记忆条数: {len(memories_after_1)}")
    assert len(memories_after_1) >= 1, "会话1后应至少写入 1 条长期记忆"
    print()

    # 会话 2（新会话，同一 thread_id）：问「我喜欢喝什么」
    print("[会话 2] 用户: 我喜欢喝什么？")
    result2 = graph.invoke({
        "messages": [HumanMessage(content="我喜欢喝什么？")],
        "thread_id": THREAD_ID,
    })
    messages2 = result2.get("messages") or []
    last2 = messages2[-1] if messages2 else None
    content2 = getattr(last2, "content", str(last2)) if last2 else ""
    print(f"        助手: {content2[:200]}...")

    # 验证：回复中应包含「咖啡」（基于长期记忆）
    assert "咖啡" in content2, (
        f"长期记忆验证失败：期望回复中包含「咖啡」，实际: {content2[:150]}..."
    )
    print()
    print("        长期记忆验证通过：助手依据跨会话记忆回答了「咖啡」。")

    print()
    print("=" * 60)
    print("阶段四测试完成.")
    print("=" * 60)


if __name__ == "__main__":
    main()
