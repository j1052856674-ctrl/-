"""
PRD Agent CLI
命令行交互式PRD生成
"""

import sys
from skill_code import start, continue_, get_status


def main():
    if len(sys.argv) < 2:
        # 交互模式
        print("=" * 60)
        print("PRD Generator - 智能产品需求文档生成器")
        print("=" * 60)
        print("\n请描述你想做的产品（例如：帮我做一个电商小程序）\n")

        user_input = input("> ")

        # 开始
        print("\n[1/5] 解析需求中...")
        result = start(user_input)

        print("\n" + "=" * 60)
        print(result["message"])
        print("=" * 60)

        # 选择模式
        print("\n请输入选择: ", end="")
        mode_input = input()
        result = continue_(mode_input)

        print("\n" + "=" * 60)
        print(result["message"])
        print("=" * 60)

        # 选择模板
        print("\n请输入选择: ", end="")
        template_input = input()
        result = continue_(template_input)

        print("\n" + "=" * 60)
        print(result["message"])
        print("=" * 60)

        # 完成
        print("\n" + "=" * 60)
        print("PRD生成完成！")
        print("=" * 60)

    else:
        # 一句话模式
        user_input = sys.argv[1]
        print(f"正在生成PRD: {user_input}")
        print("-" * 50)

        result = start(user_input)
        print(result["message"])


if __name__ == "__main__":
    main()