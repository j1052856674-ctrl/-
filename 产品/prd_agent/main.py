"""
PRD Agent - 主入口
整合自 product_research_agent 和 prd_generation
"""

from core import ModelRegistry, ModelSelector, ModelType, ModelProvider, ModelConfig
from skill import PRDGenerationSkill


def setup_model_registry() -> ModelRegistry:
    """设置模型注册中心"""
    registry = ModelRegistry()

    # 注册默认模型（本地Ollama）
    registry.register(ModelConfig(
        name="ollama-llama3",
        model_type=ModelType.LOCAL,
        provider=ModelProvider.OLLAMA,
        model_id="llama3.1:latest",
        api_base="http://localhost:11434",
        temperature=0.7,
        max_tokens=4096,
        enabled=True
    ))

    # 可以继续添加其他模型...

    return registry


def create_skill() -> PRDGenerationSkill:
    """创建PRD生成Skill实例"""
    registry = setup_model_registry()
    selector = ModelSelector(registry)

    # 设置默认模型
    selector.set_default("ollama-llama3")

    return PRDGenerationSkill(selector)


# CLI入口
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("用法: python main.py <产品描述>")
        print("示例: python main.py '帮我做一个电商小程序的PRD'")
        sys.exit(1)

    product_desc = sys.argv[1]

    print(f"正在生成PRD: {product_desc}")
    print("-" * 50)

    # 创建Skill并生成
    skill = create_skill()
    result = skill.generate_from_one_sentence(product_desc)

    if result["success"]:
        print(f"\n✓ PRD生成成功!")
        print(f"  版本: v{result['version']}")
        print(f"  快照ID: {result['snapshot_id']}")
        print(f"\n--- PRD内容预览 ---")
        print(result['prd']['markdown'][:500] + "...")
    else:
        print(f"\n✗ PRD生成失败")