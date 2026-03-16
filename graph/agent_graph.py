"""
阶段二 + 三 + 四：LangGraph Agent 图、短期记忆与长期记忆。
状态：messages、thread_id（可选，用于长期记忆）。
短期记忆：调用 LLM 前仅传入最近 SHORT_MEMORY_WINDOW 条消息。
长期记忆：agent 前注入已存储记忆；agent 后若用户说「记住…」则写入记忆。
"""

import os
import re
from typing import Any, Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import NotRequired, TypedDict

from memory.long_term_store import get_long_term_memories, save_long_term_memory
from tools import ALL_TOOLS

load_dotenv()

# 短期记忆：传入 LLM 的最近消息条数
SHORT_MEMORY_WINDOW = 20

# 长期记忆：写入规则——用户消息包含以下关键词时触发写入
LONG_MEMORY_TRIGGERS = re.compile(
    r"记住|我的偏好是|请记住|帮我记住|要记住",
    re.IGNORECASE,
)

SYSTEM_PROMPT = """你是一个有帮助的助手，具备以下能力：
1. 工具：你可以使用提供的工具（如搜索、计算、查时间等）来回答用户问题，需要时请主动调用工具。
2. 短期记忆：当前对话中的历史消息会作为上下文提供给你，请基于上下文进行连贯对话。
3. 长期记忆：你会看到来自过往对话的长期记忆（用户偏好、重要事实等），请优先依据这些信息回答相关问题；当用户明确要求“记住”某件事时，请将关键信息写入长期记忆。
请用简洁、准确的方式回答，并在需要时先调用工具再回复。"""


class AgentState(MessagesState):
    """图状态：继承 messages，增加 thread_id 用于长期记忆。"""
    thread_id: NotRequired[str | None]


def _get_llm() -> ChatOpenAI:
    """智谱 API（兼容 OpenAI 接口）。"""
    api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL") or "https://open.bigmodel.cn/api/paas/v4/"
    model = os.getenv("CHAT_MODEL", "glm-4-flash")
    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=0.2,
    )


def _build_messages_with_memory(state: AgentState) -> list:
    """拼接：系统提示 + 长期记忆 + 最近 N 条对话。"""
    thread_id = state.get("thread_id")
    memories = get_long_term_memories(thread_id, top_k=10)
    memory_block = ""
    if memories:
        memory_block = "\n\n【长期记忆（请优先参考）】\n" + "\n".join(f"- {m}" for m in memories)
    system_content = SYSTEM_PROMPT + memory_block
    system_msg = SystemMessage(content=system_content)

    messages = state["messages"]
    if len(messages) > SHORT_MEMORY_WINDOW:
        messages = list(messages[-SHORT_MEMORY_WINDOW:])
    return [system_msg] + list(messages)


def _agent_node(state: AgentState) -> dict[str, Any]:
    """Agent 节点：注入长期记忆与系统提示，仅将最近 N 条对话传入 LLM。"""
    to_send = _build_messages_with_memory(state)
    llm = _get_llm().bind_tools(ALL_TOOLS)
    response = llm.invoke(to_send)
    return {"messages": [response]}


def _last_user_content(state: AgentState) -> str:
    """取最后一条用户消息的 content。"""
    for m in reversed(state["messages"]):
        if isinstance(m, HumanMessage):
            return getattr(m, "content", "") or ""
    return ""


def _should_save_memory(state: AgentState) -> bool:
    """是否应写入长期记忆：最后一条用户消息包含触发词。"""
    return bool(LONG_MEMORY_TRIGGERS.search(_last_user_content(state)))


def _memory_writer_node(state: AgentState) -> dict[str, Any]:
    """记忆写入节点：将最后一条用户消息摘要写入长期记忆。"""
    content = _last_user_content(state)
    if not content.strip():
        return {}
    # 摘要：截断并去噪，最多 200 字
    summary = content.strip()[:200]
    thread_id = state.get("thread_id")
    save_long_term_memory(thread_id, summary)
    return {}


def _agent_route(state: AgentState) -> Literal["tools", "memory_writer", "__end__"]:
    """Agent 之后的路由：有 tool_calls 走 tools，否则若需写入记忆走 memory_writer，否则结束。"""
    messages = state.get("messages") or []
    if not messages:
        return "__end__"
    last = messages[-1]
    if getattr(last, "tool_calls", None):
        return "tools"
    if _should_save_memory(state):
        return "memory_writer"
    return "__end__"


def create_agent_graph():
    """
    构建并编译 Agent 图。
    状态：messages、thread_id（可选）。
    节点：agent；tools；memory_writer（长期记忆写入）。
    边：START→agent；agent→tools|memory_writer|END；tools→agent；memory_writer→END。
    """
    builder = StateGraph(AgentState)

    builder.add_node("agent", _agent_node)
    builder.add_node("tools", ToolNode(ALL_TOOLS))
    builder.add_node("memory_writer", _memory_writer_node)

    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", _agent_route)
    builder.add_edge("tools", "agent")
    builder.add_edge("memory_writer", END)

    return builder.compile()
