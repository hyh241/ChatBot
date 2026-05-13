"""
主程序入口
实现命令行交互界面
"""

import sys
from .config_loader import ConfigLoader
from .session_manager import SessionManager
from .chat_engine import ChatEngine


def parse_user_input(user_input: str) -> tuple:
    """
    解析用户输入，提取用户名和消息内容
    格式要求：【用户名：消息内容】

    Args:
        user_input: 用户原始输入

    Returns:
        (username, message) 元组，解析失败返回 (None, None)
    """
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


def display_help():
    """显示帮助信息"""
    print("\n" + "=" * 50)
    print("帮助信息")
    print("=" * 50)
    print("输入格式：【用户名：对话内容】")
    print("示例：张三：你好，请介绍一下自己")
    print("\n特殊命令：")
    print("  help     - 显示此帮助信息")
    print("  users    - 查看活跃用户列表")
    print("  stats <用户名> - 查看用户会话统计")
    print("  clear <用户名> - 清空用户会话历史")
    print("  quit/exit      - 退出程序")
    print("=" * 50)


def run_chatbot():
    """运行聊天机器人主程序"""

    print("\n" + "=" * 60)
    print("       智能对话机器人 v1.0")
    print("=" * 60)

    # 1. 加载配置
    try:
        config = ConfigLoader("config.yaml")
    except Exception as e:
        print(f"配置加载失败: {e}")
        sys.exit(1)

    # 2. 初始化会话管理器
    max_history = config.get_max_history()
    session_manager = SessionManager(max_history=max_history)

    # 3. 初始化聊天引擎
    chat_engine = ChatEngine(config, session_manager)

    # 4. 测试 API 连接
    if not chat_engine.test_connection():
        print("\n⚠ API 连接失败，请检查配置和网络")
        choice = input("是否继续运行？(y/n): ").strip().lower()
        if choice != 'y':
            sys.exit(0)

    # 5. 显示欢迎消息
    print("\n" + config.get_welcome_message())
    display_help()

    # 6. 主循环
    while True:
        try:
            # 获取用户输入
            user_input = input("\n>>> ").strip()

            # 空输入跳过
            if not user_input:
                continue

            # 处理退出命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n感谢使用，再见！👋\n")
                break

            # 处理帮助命令
            if user_input.lower() == 'help':
                display_help()
                continue

            # 处理查看用户列表命令
            if user_input.lower() == 'users':
                active_users = session_manager.list_active_users()
                if active_users:
                    print(f"\n活跃用户 ({len(active_users)}): {', '.join(active_users)}")
                else:
                    print("\n暂无活跃用户")
                continue

            # 处理查看统计命令
            if user_input.lower().startswith('stats'):
                parts = user_input.split(None, 1)
                if len(parts) < 2:
                    print("用法: stats <用户名>")
                    continue
                username = parts[1].strip()
                stats = session_manager.get_session_stats(username)
                print(f"\n用户统计:")
                print(f"  用户名: {stats['username']}")
                print(f"  消息数: {stats['message_count']}")
                print(f"  创建时间: {stats['created_at']}")
                print(f"  最后活跃: {stats['last_active']}")
                continue

            # 处理清空会话命令
            if user_input.lower().startswith('clear'):
                parts = user_input.split(None, 1)
                if len(parts) < 2:
                    print("用法: clear <用户名>")
                    continue
                username = parts[1].strip()
                session_manager.clear_session(username)
                continue

            # 解析用户名和消息
            username, message = parse_user_input(user_input)

            if username is None or message is None:
                print("\n⚠ 输入格式错误！请使用格式：【用户名：对话内容】")
                print("示例：张三：你好")
                continue

            # 显示正在处理的提示
            print(f"\n[{username}] 正在思考...")

            # 调用聊天引擎
            reply = chat_engine.chat(username, message)

            # 显示回复
            if reply:
                print(f"\n[AI @{username}]: {reply}")
            else:
                print(f"\n[AI @{username}]: 抱歉，我暂时无法回复，请稍后重试")

        except KeyboardInterrupt:
            print("\n\n检测到中断信号，正在退出...")
            print("感谢使用，再见！👋\n")
            break
        except EOFError:
            print("\n\n输入流结束，正在退出...")
            print("感谢使用，再见！👋\n")
            break
        except Exception as e:
            print(f"\n发生未知错误: {e}")
            print("请重试或输入 'help' 查看帮助")


if __name__ == "__main__":
    run_chatbot()
