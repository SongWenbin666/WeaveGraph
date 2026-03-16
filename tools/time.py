"""
日期时间工具：返回当前系统时间与日期，用于“现在几点”“今天几号”等问题。
"""

from datetime import datetime, timezone
from langchain_core.tools import tool


@tool
def get_current_time() -> str:
    """
    获取当前系统的日期和时间。适用于用户问“现在几点”“今天几号”“当前时间”等问题。
    无需传入参数。
    """
    now = datetime.now(timezone.utc)
    # 同时提供 UTC 和便于阅读的本地时间格式
    local = datetime.now()
    return (
        f"当前时间（本地）: {local.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"当前时间（UTC）: {now.strftime('%Y-%m-%d %H:%M:%S')} UTC"
    )
