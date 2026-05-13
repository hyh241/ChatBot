"""
会话管理模块
负责维护多用户的独立会话历史
"""

from typing import Dict, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Message:
    """单条消息数据类"""
    role: str  # 'user' 或 'assistant'
    content: str
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        """转换为字典格式（用于 API 调用）"""
        return {
            "role": self.role,
            "content": self.content
        }


@dataclass
class UserSession:
    """用户会话数据类"""
    username: str
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)

    def add_message(self, role: str, content: str) -> None:
        """
        添加消息到会话历史

        Args:
            role: 消息角色 ('user' 或 'assistant')
            content: 消息内容
        """
        self.messages.append(Message(role=role, content=content))
        self.last_active = datetime.now()

    def get_history(self, max_history: int = 10) -> List[dict]:
        """
        获取最近的会话历史

        Args:
            max_history: 最大返回消息数量

        Returns:
            消息列表（字典格式）
        """
        # 只保留最近的消息
        recent_messages = self.messages[-max_history:]
        return [msg.to_dict() for msg in recent_messages]

    def clear_history(self) -> None:
        """清空会话历史"""
        self.messages.clear()

    def get_message_count(self) -> int:
        """获取当前消息数量"""
        return len(self.messages)


class SessionManager:
    """会话管理器类"""

    def __init__(self, max_history: int = 10):
        """
        初始化会话管理器

        Args:
            max_history: 每个用户保留的最大历史消息数
        """
        self.max_history = max_history
        # 使用字典存储多用户会话 {username: UserSession}
        self.sessions: Dict[str, UserSession] = {}

    def get_or_create_session(self, username: str) -> UserSession:
        """
        获取或创建用户会话

        Args:
            username: 用户名

        Returns:
            用户会话对象
        """
        if username not in self.sessions:
            self.sessions[username] = UserSession(username=username)
            print(f"\n[系统] 为用户 '{username}' 创建新会话")
        return self.sessions[username]

    def add_user_message(self, username: str, content: str) -> None:
        """
        添加用户消息

        Args:
            username: 用户名
            content: 消息内容
        """
        session = self.get_or_create_session(username)
        session.add_message('user', content)

    def add_assistant_message(self, username: str, content: str) -> None:
        """
        添加助手回复消息

        Args:
            username: 用户名
            content: 回复内容
        """
        session = self.get_or_create_session(username)
        session.add_message('assistant', content)

    def get_session_history(self, username: str) -> List[dict]:
        """
        获取用户会话历史

        Args:
            username: 用户名

        Returns:
            消息历史列表
        """
        session = self.get_or_create_session(username)
        return session.get_history(self.max_history)

    def clear_session(self, username: str) -> None:
        """
        清空指定用户的会话历史

        Args:
            username: 用户名
        """
        if username in self.sessions:
            self.sessions[username].clear_history()
            print(f"[系统] 已清空用户 '{username}' 的会话历史")

    def list_active_users(self) -> List[str]:
        """
        列出所有活跃用户

        Returns:
            用户名列表
        """
        return list(self.sessions.keys())

    def get_session_stats(self, username: str) -> Dict[str, any]:
        """
        获取会话统计信息

        Args:
            username: 用户名

        Returns:
            统计信息字典
        """
        session = self.get_or_create_session(username)
        return {
            "username": username,
            "message_count": session.get_message_count(),
            "created_at": session.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "last_active": session.last_active.strftime("%Y-%m-%d %H:%M:%S")
        }
