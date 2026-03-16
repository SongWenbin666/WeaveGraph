"""
网页搜索工具：使用 DuckDuckGo 进行关键词搜索，供 LLM 做 tool calling。
"""

from langchain_core.tools import tool

try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """
    在互联网上搜索与给定关键词相关的内容。适用于需要最新信息、事实或文档的问题。
    请传入要搜索的关键词或短语。
    """
    if DDGS is None:
        return "错误：未安装 ddgs 或 duckduckgo-search，请执行 pip install ddgs"
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "未找到与查询相关的结果。"
        lines = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "")
            body = r.get("body", "")
            link = r.get("href", "")
            lines.append(f"{i}. {title}\n   {body}\n   链接: {link}")
        return "\n\n".join(lines)
    except Exception as e:
        return f"搜索时出错: {e!s}"
