"""
HTTP API 服务器
为 Vue 前端提供 RESTful API 接口
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from chatbot.config_loader import ConfigLoader
from chatbot.session_manager import SessionManager
from chatbot.chat_engine import ChatEngine
from chatbot.utils import parse_user_input, validate_username

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 全局初始化（避免每次请求都重新加载）
config = ConfigLoader()
session_manager = SessionManager(max_history=config.get_max_history())
chat_engine = ChatEngine(config, session_manager)


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    聊天接口

    请求体格式：
    {
        "username": "张三",
        "message": "你好"
    }

    或原始输入格式：
    {
        "input": "张三：你好"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        # 方式1：支持原始输入格式（自动解析）
        if 'input' in data:
            username, message = parse_user_input(data['input'])
            if not username or not message:
                return jsonify({
                    'success': False,
                    'error': '输入格式错误，请使用格式：用户名：消息内容'
                }), 400

        # 方式2：支持分离的用户名和消息
        elif 'username' in data and 'message' in data:
            username = data['username'].strip()
            message = data['message'].strip()

            if not validate_username(username):
                return jsonify({
                    'success': False,
                    'error': '用户名不合法'
                }), 400

            if not message:
                return jsonify({
                    'success': False,
                    'error': '消息内容不能为空'
                }), 400
        else:
            return jsonify({
                'success': False,
                'error': '请提供 input 或 username+message 参数'
            }), 400

        # 调用聊天引擎获取回复
        response = chat_engine.chat(username, message,config.get_voice_id())

        if response:
            return jsonify({
                'success': True,
                'data': {
                    'username': username,
                    'user_message': message,
                    'ai_reply': response
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': 'AI 回复失败，请稍后重试'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'message': '服务运行正常'
    })


if __name__ == '__main__':
    print("=" * 50)
    print("   聊天机器人 API 服务启动")
    print("=" * 50)
    print("服务地址: http://localhost:5000")
    print("聊天接口: POST http://localhost:5000/api/chat")
    print("健康检查: GET http://localhost:5000/api/health")
    print("-" * 50)

    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
