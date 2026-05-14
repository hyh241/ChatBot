"""
聊天引擎模块
负责与 DeepSeek API 交互，处理对话逻辑
"""
import dashscope
from openai import OpenAI
from typing import List, Optional

from .qwenTTS import qwenTTS
from .config_loader import ConfigLoader
from .session_manager import SessionManager


class ChatEngine:
    """聊天引擎类"""

    def __init__(self, config: ConfigLoader, session_manager: SessionManager):
        """
        初始化聊天引擎

        Args:
            config: 配置加载器实例
            session_manager: 会话管理器实例
        """
        self.config = config
        self.session_manager = session_manager

        # 初始化 OpenAI 客户端（使用 DeepSeek API）
        self.client = OpenAI(
            api_key=config.get_api_key(),
            base_url=config.get_base_url()
        )

        # 获取模型参数
        self.model = config.get_model()
        self.max_tokens = config.get_max_tokens()
        self.temperature = config.get_temperature()
        self.top_p = config.get_top_p()
        self.system_prompt = config.get_system_prompt()

    def chat(self, username: str, user_message: str, voic_id: str) -> Optional[str]:
        """
        处理用户对话请求

        Args:
            username: 用户名
            user_message: 用户消息内容

        Returns:
            AI 回复内容，失败时返回 None
        """
        try:
            # 1. 将用户消息添加到会话历史
            self.session_manager.add_user_message(username, user_message)

            # 2. 构建消息列表（包含系统提示词 + 会话历史）
            messages = self._build_messages(username)

            # 3. 调用 DeepSeek API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p
            )

            # 4. 提取 AI 回复
            assistant_reply = response.choices[0].message.content

            # 5. 将 AI 回复添加到会话历史
            self.session_manager.add_assistant_message(username, assistant_reply)

            # 6.生成语音文件
            response = dashscope.MultiModalConversation.call(
                model=self.config.get_tts_model(),
                # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
                api_key="sk-2808ab30f57c4c1eb09fe83df7a3d0cd",
                text=assistant_reply,
                voice=self.config.get_voice_id(),
                stream=False
            )

            return assistant_reply

        except Exception as e:
            error_msg = f"API 调用失败: {str(e)}"
            print(f"\n[错误] {error_msg}")
            return None

    def _build_messages(self, username: str) -> List[dict]:
        """
        构建完整的消息列表（包含系统提示词和历史记录）

        Args:
            username: 用户名

        Returns:
            消息列表
        """
        messages = []

        # 添加系统提示词
        if self.system_prompt:
            messages.append({
                "role": "system",
                "content": self.system_prompt
            })

        # 添加用户会话历史
        history = self.session_manager.get_session_history(username)
        messages.extend(history)

        return messages

    def test_connection(self) -> bool:
        """
        测试 API 连接是否正常

        Returns:
            连接成功返回 True，否则返回 False
        """
        try:
            print("\n正在测试 API 连接...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=10
            )
            print("✓ API 连接测试成功")
            return True
        except Exception as e:
            print(f"✗ API 连接测试失败: {e}")
            return False
