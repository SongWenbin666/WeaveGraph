"""
阶段六：FastAPI 应用，提供 /chat 与静态前端。
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.chat import run_chat
from api.schemas import ChatRequest, ChatResponse

app = FastAPI(title="WeaveGraph 聊天 Agent", description="工具调用、短期/长期记忆与可视化")

# 静态前端目录（与 api 同级下的 web 目录）
WEB_DIR = Path(__file__).resolve().parent.parent / "web"
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/")
async def index():
    """返回前端页面。"""
    index_file = WEB_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(404, "Frontend not found. Ensure web/index.html exists.")
    return FileResponse(index_file)


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """发送消息，返回助手回复与记忆状态。"""
    if not req.messages:
        raise HTTPException(400, "messages 不能为空")
    try:
        body = run_chat(messages=req.messages, thread_id=req.thread_id)
        return ChatResponse(**body)
    except Exception as e:
        raise HTTPException(500, f"对话执行失败: {e!s}") from e
