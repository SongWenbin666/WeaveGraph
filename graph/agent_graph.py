"""
阶段二：LangGraph Agent 图。
状态含 messages；节点：agent（LLM + 工具绑定）、tools（ToolNode）；边：agent → tools | END，tools → agent。
"""

import os
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, StateGraph, add_messages
from langgraph.graph.message import MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

from tools import ALL_TOOLS

load_dotenv()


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


def _agent_node(state: MessagesState) -> dict[str, Any]:
    """Agent 节点：读取 messages，调用带工具的 LLM，返回 AIMessage。"""
    llm = _get_llm().bind_tools(ALL_TOOLS)
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


def create_agent_graph():
    """
    构建并编译 Agent 图。
    状态：messages（对话历史）。
    节点：agent → 有 tool_calls 时到 tools，否则 END；tools → agent。
    """
    builder = StateGraph(MessagesState)

    builder.add_node("agent", _agent_node)
    builder.add_node("tools", ToolNode(ALL_TOOLS))

    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")

    return builder.compile()
