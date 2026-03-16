"""
长期记忆存储：进程内 dict + 可选 JSON 文件持久化，按 thread_id 区分用户/会话。
"""

import json
import os
from pathlib import Path

# 进程内存储：thread_id -> list[记忆摘要]
_store: dict[str, list[str]] = {}

# 持久化文件路径（可选，设为 None 则仅内存）
_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_MEMORY_FILE = _DATA_DIR / "long_term_memory.json"


def _load_from_disk() -> None:
    """从 JSON 文件加载到 _store（若存在）。"""
    global _store
    if not _MEMORY_FILE.exists():
        return
    try:
        with open(_MEMORY_FILE, "r", encoding="utf-8") as f:
            _store = json.load(f)
    except Exception:
        _store = {}


def _save_to_disk() -> None:
    """将 _store 写入 JSON 文件。"""
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with open(_MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(_store, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_long_term_memories(thread_id: str | None, top_k: int = 10) -> list[str]:
    """
    读取某 thread_id 的长期记忆，返回最近 top_k 条（列表顺序由新到旧）。
    thread_id 为空时使用 "default"。
    """
    if not _store:
        _load_from_disk()
    key = thread_id or "default"
    items = _store.get(key, [])
    return list(items[-top_k:]) if top_k else list(items)


def save_long_term_memory(thread_id: str | None, content: str) -> None:
    """
    追加一条长期记忆。content 为摘要文本；thread_id 为空时使用 "default"。
    会持久化到 JSON 文件（若路径已配置）。
    """
    global _store
    if not _store:
        _load_from_disk()
    key = thread_id or "default"
    if key not in _store:
        _store[key] = []
    content = (content or "").strip()
    if content:
        _store[key].append(content)
    _save_to_disk()
