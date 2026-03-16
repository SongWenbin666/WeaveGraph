"""API 请求/响应模型。"""

from typing import Any

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., description="当前会话消息列表（含历史）")
    thread_id: str | None = Field(None, description="会话/用户 ID，用于长期记忆")


class ToolCallDetail(BaseModel):
    name: str
    args: dict[str, Any]
    result: str


class ChatMessageOut(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    tool_calls: list[ToolCallDetail] | None = Field(None, description="该条助手消息触发的工具调用（可折叠展示）")


class ChatResponse(BaseModel):
    messages: list[ChatMessageOut] = Field(..., description="本轮结束后完整消息列表（含新增助手回复）")
    tool_calls_detail: list[ToolCallDetail] = Field(default_factory=list, description="本轮中所有工具调用（便于前端统一展示）")
    short_term_count: int = Field(..., description="当前短期记忆（消息）条数")
    long_term_count: int = Field(0, description="当前 thread_id 下长期记忆条数")
    long_term_preview: list[str] = Field(default_factory=list, description="长期记忆最近几条摘要，只读展示")
