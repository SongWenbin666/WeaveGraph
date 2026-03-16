"""
/chat 接口：将请求消息转为 LangChain 消息，调用图，再转为响应格式。
"""

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage

from api.schemas import ChatMessage, ChatMessageOut, ToolCallDetail
from graph.agent_graph import SHORT_MEMORY_WINDOW, create_agent_graph
from memory.long_term_store import get_long_term_memories


def _request_to_langchain(messages: list[ChatMessage]) -> list[BaseMessage]:
    """API 消息列表 -> LangChain BaseMessage 列表。"""
    out: list[BaseMessage] = []
    for m in messages:
        if m.role == "user":
            out.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            out.append(AIMessage(content=m.content))
    return out


def _extract_tool_calls_detail(messages: list[BaseMessage]) -> list[ToolCallDetail]:
    """从消息列表中提取工具调用：AIMessage.tool_calls 与对应 ToolMessage 的 content 配对。"""
    detail: list[ToolCallDetail] = []
    tool_results: dict[str, str] = {}
    for m in messages:
        if isinstance(m, ToolMessage):
            tid = getattr(m, "tool_call_id", None) or ""
            tool_results[tid] = getattr(m, "content", "") or ""
    for m in messages:
        if not isinstance(m, AIMessage):
            continue
        for tc in getattr(m, "tool_calls", []) or []:
            name = getattr(tc, "name", None) or (tc.get("name") if isinstance(tc, dict) else "")
            args = getattr(tc, "args", None) or (tc.get("args") if isinstance(tc, dict) else {})
            if isinstance(args, str):
                try:
                    import json
                    args = json.loads(args)
                except Exception:
                    args = {}
            tid = getattr(tc, "id", None) or (tc.get("id") if isinstance(tc, dict) else "")
            result = tool_results.get(tid, "")
            detail.append(ToolCallDetail(name=name or "unknown", args=args or {}, result=result))
    return detail


def _langchain_to_out(messages: list[BaseMessage]) -> list[ChatMessageOut]:
    """LangChain 消息列表 -> API 输出的消息列表（含 tool_calls 嵌入）。"""
    out: list[ChatMessageOut] = []
    tool_results: dict[str, str] = {}
    for m in messages:
        if isinstance(m, ToolMessage):
            tid = getattr(m, "tool_call_id", None) or ""
            tool_results[tid] = getattr(m, "content", "") or ""

    for m in messages:
        if isinstance(m, HumanMessage):
            out.append(ChatMessageOut(role="user", content=getattr(m, "content", "") or ""))
        elif isinstance(m, AIMessage):
            content = getattr(m, "content", "") or ""
            tool_calls = getattr(m, "tool_calls", None) or []
            details: list[ToolCallDetail] = []
            for tc in tool_calls:
                name = getattr(tc, "name", None) or (tc.get("name") if isinstance(tc, dict) else "")
                args = getattr(tc, "args", None) or (tc.get("args") if isinstance(tc, dict) else {})
                if isinstance(args, str):
                    try:
                        import json
                        args = json.loads(args)
                    except Exception:
                        args = {}
                tid = getattr(tc, "id", None) or (tc.get("id") if isinstance(tc, dict) else "")
                result = tool_results.get(tid, "")
                details.append(ToolCallDetail(name=name or "unknown", args=args or {}, result=result))
            out.append(ChatMessageOut(
                role="assistant",
                content=content,
                tool_calls=details if details else None,
            ))
        # ToolMessage 已合并到对应 AIMessage 的 tool_calls[].result，不再单独一条
    return out


def run_chat(messages: list[ChatMessage], thread_id: str | None) -> dict:
    """
    执行一轮对话：请求消息 + thread_id -> 调用图 -> 返回响应体（含 messages、tool_calls_detail、短期/长期记忆统计）。
    """
    lc_messages = _request_to_langchain(messages)
    graph = create_agent_graph()
    state = {"messages": lc_messages, "thread_id": thread_id}
    result = graph.invoke(state)
    out_messages = result.get("messages") or []

    messages_out = _langchain_to_out(out_messages)
    tool_calls_detail = _extract_tool_calls_detail(out_messages)
    short_term_count = len(out_messages)
    long_term_count = 0
    long_term_preview: list[str] = []
    if thread_id:
        long_term_preview = get_long_term_memories(thread_id, top_k=5)
        long_term_count = len(get_long_term_memories(thread_id, top_k=999))

    return {
        "messages": [m.model_dump() for m in messages_out],
        "tool_calls_detail": [t.model_dump() for t in tool_calls_detail],
        "short_term_count": short_term_count,
        "long_term_count": long_term_count,
        "long_term_preview": long_term_preview,
    }
