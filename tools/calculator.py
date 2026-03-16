"""
简单计算器工具：对数学表达式进行安全求值，供 LLM 做 tool calling。
仅允许数字与四则运算符号，避免执行任意代码。
"""

import re
from langchain_core.tools import tool

# 只允许数字、空格和 + - * / ( )
_SAFE_EXPR = re.compile(r"^[\d\s+\-*/().]+$")


@tool
def calculator(expression: str) -> str:
    """
    计算一个数学表达式的结果。只支持数字与四则运算（+、-、*、/）以及括号。
    请传入一个合法的数学表达式字符串，例如 "3 + 5" 或 "(10 - 2) * 3"。
    """
    expr = expression.strip()
    if not expr:
        return "错误：表达式不能为空。"
    if not _SAFE_EXPR.match(expr):
        return "错误：仅允许数字和运算符 + - * / ( )，请勿包含其他字符。"
    try:
        # 使用 eval 在受限字符集下相对安全，且不引入 exec/__builtins__
        result = eval(expr)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return str(result)
    except ZeroDivisionError:
        return "错误：除数不能为零。"
    except Exception as e:
        return f"计算错误: {e!s}"
