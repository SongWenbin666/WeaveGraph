"""
阶段一：工具单独调用验证脚本。
在项目根目录执行: python scripts/verify_tools.py
"""

import sys
from pathlib import Path

# 将项目根目录加入 path，便于导入 tools
_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

from tools import ALL_TOOLS, web_search, get_current_time, calculator


def main() -> None:
    print("=" * 60)
    print("阶段一 - 工具验证")
    print("=" * 60)

    # 1. 计算器
    print("\n[1] calculator")
    out = calculator.invoke({"expression": "3 + 5 * 2"})
    print(f"    输入: 3 + 5 * 2 -> 输出: {out}")
    assert out == "13", f"期望 13，得到 {out}"
    print("    通过.")

    # 2. 当前时间
    print("\n[2] get_current_time")
    out = get_current_time.invoke({})
    print(f"    输出: {out[:80]}...")
    assert "当前时间" in out and ":" in out
    print("    通过.")

    # 3. 网页搜索（可能受网络影响）
    print("\n[3] web_search")
    out = web_search.invoke({"query": "LangChain", "max_results": 2})
    print(f"    输入: query='LangChain', max_results=2")
    print(f"    输出长度: {len(out)} 字符, 前 200 字: {out[:200]}...")
    if "错误" in out:
        print("    注意: 搜索报错（可能是网络或未安装 duckduckgo-search），请检查环境。")
    else:
        print("    通过.")

    print("\n" + "=" * 60)
    print("ALL_TOOLS 列表:", [t.name for t in ALL_TOOLS])
    print("验证完成.")
    print("=" * 60)


if __name__ == "__main__":
    main()
