import os
import requests
import dashscope

from chatbot.qwenTTS import VOICE_SAVE_DIR

"""
    生成音色的
"""
# ======= 常量配置 =======
DEFAULT_TARGET_MODEL = "qwen3-tts-vd-2026-01-26"  # 声音设计、语音合成要使用相同的模型
DEFAULT_PREFERRED_NAME = "custom_voice"

# 声音描述：用自然语言描述期望的声音特质
VOICE_PROMPT = "年轻活泼的女性声音，语速较快，带有明显的上扬语调，适合介绍时尚产品。"


def create_voice_by_design(voice_prompt: str,
                           target_model: str = DEFAULT_TARGET_MODEL,
                           preferred_name: str = DEFAULT_PREFERRED_NAME) -> str:
    """
    通过声音描述创建音色，并返回 voice 参数
    """
    # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
    api_key = "sk-2808ab30f57c4c1eb09fe83df7a3d0cd"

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


if __name__ == '__main__':
    # 以下为北京地域url，若使用新加坡地域的模型，需将url替换为：https://dashscope-intl.aliyuncs.com/api/v1
    dashscope.base_http_api_url = 'https://dashscope.aliyuncs.com/api/v1'

    voice_id = create_voice_by_design(VOICE_PROMPT)
    print(f"创建的音色ID: {voice_id}")

    text = "大家好，欢迎来到我们的直播间！今天给大家推荐的这款产品真的超级好用。"
    response = dashscope.MultiModalConversation.call(
        model=DEFAULT_TARGET_MODEL,
        # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
        api_key="sk-2808ab30f57c4c1eb09fe83df7a3d0cd",
        text=text,
        voice=voice_id,
        stream=False
    )
    print(response)

    # 确保保存目录存在
    os.makedirs(VOICE_SAVE_DIR, exist_ok=True)

    # 从 response 中提取音频信息
    try:
        output = response.get("output", {})
        audio_info = output.get("audio", {})

        # 提取音频 ID
        audio_id = audio_info.get("id", "")
        print(f"音频ID: {audio_id}")

        # 提取音频 URL
        audio_url = audio_info.get("url", "")
        if audio_url:
            print(f"音频URL: {audio_url}")

            # 下载音频文件
            audio_response = requests.get(audio_url)
            if audio_response.status_code == 200:
                # 使用时间戳生成唯一文件名
                import time

                timestamp = int(time.time())
                filename = f"{audio_id}_{timestamp}.wav"
                filepath = os.path.join(VOICE_SAVE_DIR, filename)

                # 保存文件
                with open(filepath, "wb") as f:
                    f.write(audio_response.content)

                print(f"✓ 音频文件已保存到: {filepath}")
                print(f"  文件大小: {len(audio_response.content)} bytes")
            else:
                print(f"✗ 下载音频失败: HTTP {audio_response.status_code}")
        else:
            print("✗ 未找到音频URL")

    except Exception as e:
        print(f"✗ 处理音频时出错: {e}")
        import traceback

        traceback.print_exc()