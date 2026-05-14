"""
配置加载模块
负责读取和解析 YAML 配置文件
"""

import os
from typing import Dict, Any

import yaml


class ConfigLoader:
    """配置加载器类"""

    def __init__(self, config_path: str = None):  # 默认值是 None
        if config_path is None:  # 不传参数时为 True
            # 自动计算绝对路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            self.config_path = os.path.join(project_root, "config.yaml")
        else:
            self.config_path = config_path

        self.config = {}
        self.load_config()

    def load_config(self) -> None:
        """
        加载配置文件
        如果文件不存在则抛出异常
        """
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            print(f"✓ 配置文件加载成功: {self.config_path}")
        except yaml.YAMLError as e:
            raise Exception(f"配置文件解析失败: {e}")


    def get_api_key(self) -> str:
        """获取 API Key"""
        api_key = self.config.get('api', {}).get('api_key', '')
        if not api_key or api_key == "your_deepseek_api_key_here":
            print("⚠ 警告: 请在 config.yaml 中配置有效的 API Key")
        return api_key

    def get_base_url(self) -> str:
        """获取 API 基础 URL"""
        return self.config.get('api', {}).get('base_url', 'https://api.deepseek.com/v1')

    def get_model(self) -> str:
        """获取模型名称"""
        return self.config.get('api', {}).get('model', 'deepseek-chat')

    def get_max_tokens(self) -> int:
        """获取最大 token 数"""
        return self.config.get('model_params', {}).get('max_tokens', 1024)

    def get_temperature(self) -> float:
        """获取 temperature 参数"""
        return self.config.get('model_params', {}).get('temperature', 0.7)

    def get_top_p(self) -> float:
        """获取 top_p 参数"""
        return self.config.get('model_params', {}).get('top_p', 0.95)

    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        return self.config.get('system_prompt', '')

    def get_max_history(self) -> int:
        """获取最大历史消息数"""
        return self.config.get('session', {}).get('max_history', 10)

    def get_welcome_message(self) -> str:
        """获取欢迎消息"""
        return self.config.get('session', {}).get('welcome_message', '')

    def get_all_config(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self.config.copy()

    def get_voice_prompt(self) -> str:
        """获取音色提示词"""
        return self.config.get('tts', {}).get('voice_prompt', '')

    def get_voice_id(self) -> str:
        """获取音色id"""
        return self.config.get('tts', {}).get('voice_id', '')

    def get_tts_model(self) -> str:
        """获取音色id"""
        return self.config.get('tts', {}).get('t', 'TTS_model')

    def get_voice_save_path(self) -> str:
        """获取音色保存目录"""
        return self.config.get('tts', {}).get('voice_save_path', '')