"""
主程序入口
实现命令行交互界面
"""

import os
import sys

try:
    from .config_loader import ConfigLoader
    from .session_manager import SessionManager
    from .chat_engine import ChatEngine
    from .utils import parse_user_input
except ImportError:
    from chatbot.config_loader import ConfigLoader
    from chatbot.session_manager import SessionManager
    from chatbot.chat_engine import ChatEngine
    from chatbot.utils import parse_user_input


def main():
    """主函数：初始化并启动聊天机器人"""
    print("=" * 50)
    print("   欢迎使用智能聊天机器人")
    print("=" * 50)

    try:
        # 1. 加载配置 - 使用项目根目录的绝对路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        config_path = os.path.join(project_root, "config.yaml")

        config = ConfigLoader(config_path=config_path)

        # 2. 初始化会话管理器
        max_history = config.get_max_history()
        session_manager = SessionManager(max_history=max_history)

        # 3. 初始化聊天引擎
        chat_engine = ChatEngine(config, session_manager)

        # 4. 测试 API 连接
        if not chat_engine.test_connection():
            print("\n⚠ API 连接失败，请检查配置后重试")
            return

        # 5. 显示欢迎消息
        welcome_message = config.get_welcome_message()
        print(f"\n{welcome_message}")
        print("\n输入格式：用户名：消息内容")
        print("输入 'quit' 或 'exit' 退出程序")
        print("-" * 50)

        # 6. 主循环：接收用户输入
        while True:
            try:
                user_input = input("\n请输入：").strip()

                # 检查退出命令
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n感谢使用，再见！")
                    break

                # 解析用户输入
                username, message = parse_user_input(user_input)

                if not username or not message:
                    print("⚠ 输入格式错误，请使用格式：用户名：消息内容")
                    continue

                # 调用聊天引擎获取回复
                print("\n[思考中...]")
                response = chat_engine.chat(username, message)

                if response:
                    from chatbot.utils import format_chat_message
                    print(format_chat_message(username, response))
                else:
                    print("⚠ 抱歉，未能获取回复，请稍后重试")

            except KeyboardInterrupt:
                print("\n\n检测到中断信号，程序退出")
                break
            except EOFError:
                print("\n\n输入流结束，程序退出")
                break

    except FileNotFoundError as e:
        print(f"\n错误：{e}")
        print("请确保 config.yaml 文件存在且配置正确")
    except Exception as e:
        print(f"\n发生未知错误：{e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
