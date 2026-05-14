import os
import requests
import dashscope

# ======= 常量配置 =======
DEFAULT_TARGET_MODEL = "qwen3-tts-vd-2026-01-26"  # 声音设计、语音合成要使用相同的模型
DEFAULT_PREFERRED_NAME = "custom_voice"
VOICE_SAVE_DIR = "F:/voice"

# 声音描述：用自然语言描述期望的声音特质
VOICE_PROMPT = "年轻活泼的女性声音，语速较快，带有明显的上扬语调，适合介绍时尚产品。"

class qwenTTS:
    def create_voice_by_design(voice_prompt: str,
                               target_model: str = DEFAULT_TARGET_MODEL,
                               preferred_name: str = DEFAULT_PREFERRED_NAME) -> str:
        """
        通过声音描述创建音色，并返回 voice 参数
        """
        # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
        api_key = os.getenv("DASHSCOPE_API_KEY")

        # 确保保存目录存在
        os.makedirs(VOICE_SAVE_DIR, exist_ok=True)

        # 以下为北京地域url，若使用新加坡地域的模型，需将url替换为：https://dashscope-intl.aliyuncs.com/api/v1/services/audio/tts/customization
        url = "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/customization"
        payload = {
            "model": "qwen-voice-design",
            "input": {
                "action": "create",
                "target_model": target_model,
                "preferred_name": preferred_name,
                "voice_prompt": voice_prompt,
                "preview_text": "大家好，欢迎来到我们的直播间！今天给大家推荐的这款产品真的超级好用。",
                "language": "zh"
            },
            "parameters": {
                "sample_rate": 24000,
                "response_format": "wav"
            }
        }
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        resp = requests.post(url, json=payload, headers=headers)
        if resp.status_code != 200:
            raise RuntimeError(f"创建 voice 失败: {resp.status_code}, {resp.text}")

        result = resp.json()
        # 返回预览音频（可选：先试听确认效果）
        preview_audio = result.get("output", {}).get("preview_audio")
        if preview_audio:
            import base64
            audio_data = base64.b64decode(preview_audio["data"])
            with open("preview_audio.wav", "wb") as f:
                f.write(audio_data)
            print(f"预览音频已保存到 preview_audio.wav ({len(audio_data)} bytes)")

        try:
            return result["output"]["voice"]
        except (KeyError, ValueError) as e:
            raise RuntimeError(f"解析 voice 响应失败: {e}")
