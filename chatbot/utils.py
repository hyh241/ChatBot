"""
通用工具函数模块
提供可复用的辅助功能，供本项目和其他项目调用
"""

from typing import Tuple, Optional


def parse_user_input(user_input: str) -> Tuple[Optional[str], Optional[str]]:
    """
    解析用户输入，提取用户名和消息内容
    格式要求：用户名：消息内容（支持中文冒号和英文冒号）

    Args:
        user_input: 用户原始输入字符串

    Returns:
        (username, message) 元组
        - 成功：返回 ("用户名", "消息内容")
        - 失败：返回 (None, None)

    Examples:
        >>> parse_user_input("张三：你好")
        ('张三', '你好')

        >>> parse_user_input("LiSi: Hello")
        ('LiSi', 'Hello')

        >>> parse_user_input("无效输入")
        (None, None)
    """
    if not user_input or not isinstance(user_input, str):
        return None, None

    # 检查是否包含中文冒号或英文冒号
    if '：' in user_input:
        parts = user_input.split('：', 1)
    elif ':' in user_input:
        parts = user_input.split(':', 1)
    else:
        return None, None

    if len(parts) != 2:
        return None, None

    username = parts[0].strip()
    message = parts[1].strip()

    # 验证用户名和消息不为空
    if not username or not message:
        return None, None

    return username, message


def format_chat_message(username: str, message: str, prefix: str = "AI") -> str:
    """
    格式化聊天消息

    Args:
        username: 用户名
        message: 消息内容
        prefix: 前缀标识（默认 "AI"）

    Returns:
        格式化后的消息字符串

    Examples:
        >>> format_chat_message("张三", "你好", "AI")
        '[AI @张三]: 你好'
    """
    return f"[{prefix} @{username}]: {message}"


def validate_username(username: str) -> bool:
    """
    验证用户名是否合法

    Args:
        username: 待验证的用户名

    Returns:
        合法返回 True，否则返回 False
    """
    if not username or not isinstance(username, str):
        return False

    # 用户名长度限制
    if len(username) < 1 or len(username) > 50:
        return False

    # 不能包含特殊字符
    invalid_chars = ['：', ':', '\n', '\r']
    if any(char in username for char in invalid_chars):
        return False

    return True
