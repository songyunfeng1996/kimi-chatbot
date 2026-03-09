#!/usr/bin/env python3
"""
Kimi (Moonshot AI) 对话机器人
支持多轮对话、上下文记忆、流式输出
"""

import os
import sys

try:
    from openai import OpenAI
except ImportError:
    print("缺少依赖，正在安装 openai 库...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openai"])
    from openai import OpenAI


# Kimi API 配置
KIMI_API_BASE = "https://api.moonshot.cn/v1"
DEFAULT_MODEL = "moonshot-v1-8k"

# 可选模型列表
AVAILABLE_MODELS = {
    "1": "moonshot-v1-8k",
    "2": "moonshot-v1-32k",
    "3": "moonshot-v1-128k",
}

# 系统提示词
DEFAULT_SYSTEM_PROMPT = "你是 Kimi，由 Moonshot AI 提供的人工智能助手。你更擅长中文和英文的对话。你会为用户提供安全、有帮助、准确的回答。"


def get_api_key() -> str:
    """获取 API Key，优先从环境变量读取，否则提示用户输入"""
    api_key = os.environ.get("KIMI_API_KEY") or os.environ.get("MOONSHOT_API_KEY")
    if api_key:
        return api_key

    print("=" * 50)
    print("未检测到 KIMI_API_KEY 环境变量")
    print("请输入你的 Kimi API Key (从 https://platform.moonshot.cn 获取):")
    print("=" * 50)
    api_key = input("API Key: ").strip()
    if not api_key:
        print("错误: API Key 不能为空")
        sys.exit(1)
    return api_key


def select_model() -> str:
    """让用户选择模型"""
    print("\n请选择模型 (直接回车使用默认 moonshot-v1-8k):")
    for key, model in AVAILABLE_MODELS.items():
        marker = " [默认]" if model == DEFAULT_MODEL else ""
        print(f"  {key}. {model}{marker}")

    choice = input("\n选择 (1/2/3): ").strip()
    model = AVAILABLE_MODELS.get(choice, DEFAULT_MODEL)
    print(f"已选择模型: {model}\n")
    return model


def create_client(api_key: str) -> OpenAI:
    """创建 OpenAI 兼容客户端"""
    return OpenAI(
        api_key=api_key,
        base_url=KIMI_API_BASE,
    )


def chat(
    client: OpenAI,
    messages: list[dict],
    model: str,
    stream: bool = True,
) -> str:
    """发送对话请求并返回回复内容"""
    if stream:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
            stream=True,
        )
        full_reply = ""
        for chunk in response:
            delta = chunk.choices[0].delta
            if delta.content:
                print(delta.content, end="", flush=True)
                full_reply += delta.content
        print()  # 换行
        return full_reply
    else:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
        )
        reply = response.choices[0].message.content or ""
        print(reply)
        return reply


def print_help():
    """打印帮助信息"""
    print(
        """
可用命令:
  /help     - 显示此帮助信息
  /clear    - 清除对话历史，开始新对话
  /history  - 显示当前对话历史
  /model    - 切换模型
  /system   - 修改系统提示词
  /exit     - 退出程序
  /quit     - 退出程序
"""
    )


def print_banner():
    """打印欢迎横幅"""
    print(
        r"""
 _  ___           _    ____ _           _   _           _
| |/ (_)_ __ ___ (_)  / ___| |__   __ _| |_| |__   ___ | |_
| ' /| | '_ ` _ \| | | |   | '_ \ / _` | __| '_ \ / _ \| __|
| . \| | | | | | | | | |___| | | | (_| | |_| |_) | (_) | |_
|_|\_\_|_| |_| |_|_|  \____|_| |_|\__,_|\__|_.__/ \___/ \__|

Kimi 对话机器人 - 由 Moonshot AI 驱动
输入 /help 查看可用命令，输入 /exit 退出
"""
    )


def main():
    """主函数"""
    print_banner()

    # 获取 API Key
    api_key = get_api_key()

    # 选择模型
    model = select_model()

    # 创建客户端
    client = create_client(api_key)

    # 初始化对话历史
    system_prompt = DEFAULT_SYSTEM_PROMPT
    messages: list[dict] = [{"role": "system", "content": system_prompt}]

    print("开始对话吧！(输入 /help 查看命令)\n")
    print("-" * 50)

    while True:
        try:
            user_input = input("\n你: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n再见！👋")
            break

        if not user_input:
            continue

        # 处理命令
        if user_input.startswith("/"):
            cmd = user_input.lower()

            if cmd in ("/exit", "/quit"):
                print("再见！👋")
                break

            elif cmd == "/help":
                print_help()
                continue

            elif cmd == "/clear":
                messages = [{"role": "system", "content": system_prompt}]
                print("✅ 对话历史已清除，开始新对话。")
                continue

            elif cmd == "/history":
                print("\n--- 对话历史 ---")
                for msg in messages:
                    role = msg["role"]
                    content = msg["content"]
                    if role == "system":
                        print(f"[系统] {content[:80]}...")
                    elif role == "user":
                        print(f"[你] {content}")
                    elif role == "assistant":
                        print(f"[Kimi] {content}")
                print("--- 历史结束 ---\n")
                continue

            elif cmd == "/model":
                model = select_model()
                continue

            elif cmd.startswith("/system"):
                new_prompt = user_input[7:].strip()
                if new_prompt:
                    system_prompt = new_prompt
                else:
                    print("请输入新的系统提示词:")
                    system_prompt = input("> ").strip() or DEFAULT_SYSTEM_PROMPT
                messages[0] = {"role": "system", "content": system_prompt}
                print(f"✅ 系统提示词已更新为: {system_prompt[:50]}...")
                continue

            else:
                print(f"未知命令: {user_input}，输入 /help 查看可用命令")
                continue

        # 添加用户消息
        messages.append({"role": "user", "content": user_input})

        # 发送请求
        print("\nKimi: ", end="", flush=True)
        try:
            reply = chat(client, messages, model, stream=True)
            # 添加助手回复到历史
            messages.append({"role": "assistant", "content": reply})
        except Exception as e:
            error_msg = str(e)
            print(f"\n❌ 请求出错: {error_msg}")
            # 移除失败的用户消息
            if messages and messages[-1]["role"] == "user":
                messages.pop()

            if "auth" in error_msg.lower() or "api key" in error_msg.lower():
                print("提示: 请检查你的 API Key 是否正确")
            elif "rate" in error_msg.lower():
                print("提示: 请求频率过高，请稍后再试")
            elif "context" in error_msg.lower() or "token" in error_msg.lower():
                print("提示: 上下文过长，建议使用 /clear 清除历史或切换到更大的模型")


if __name__ == "__main__":
    main()
