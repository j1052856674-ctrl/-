"""
PRD Agent - 原型生成器
"""

from ..models import ContentBlock


class PrototypeGenerator:
    """交互原型生成器"""

    def generate(self, product_type: str = "Data Agent") -> ContentBlock:
        """生成交互原型HTML"""
        html = self._generate_html(product_type)

        return ContentBlock(
            id="prototype_main",
            type="prototype",
            title=f"{product_type} 交互原型",
            content=html,
            metadata={"pages": ["home", "query", "result", "error"], "format": "html"}
        )

    def _generate_html(self, product_type: str) -> str:
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{product_type}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        .page {{ display: none; }}
        .page.active {{ display: block; }}
    </style>
</head>
<body class="bg-gray-100 min-h-screen">
    <!-- 顶部导航 -->
    <nav class="bg-white shadow-sm border-b">
        <div class="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg"></div>
                <span class="font-semibold text-gray-800">{product_type}</span>
            </div>
            <div class="flex items-center space-x-4">
                <button class="text-gray-500 hover:text-gray-700">
                    <i class="fas fa-history"></i> 历史
                </button>
                <button class="text-gray-500 hover:text-gray-700">
                    <i class="fas fa-cog"></i> 设置
                </button>
            </div>
        </div>
    </nav>

    <!-- 主内容区 -->
    <div class="max-w-7xl mx-auto px-4 py-6">
        <!-- 页面1: 首页/查询页 -->
        <div id="page-home" class="page active">
            <div class="bg-white rounded-xl shadow-sm p-8">
                <h2 class="text-xl font-semibold text-gray-800 mb-6">智能数据查询</h2>

                <!-- 查询输入框 -->
                <div class="relative">
                    <textarea
                        class="w-full h-32 p-4 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                        placeholder="请描述您需要查询的数据，例如：查询本月交易额最高的前10家商户"></textarea>
                    <div class="absolute bottom-3 right-3 flex space-x-2">
                        <button class="p-2 text-gray-400 hover:text-gray-600">
                            <i class="fas fa-microphone"></i>
                        </button>
                        <button class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                            <i class="fas fa-search mr-2"></i>查询
                        </button>
                    </div>
                </div>

                <!-- 快捷推荐 -->
                <div class="mt-6">
                    <span class="text-sm text-gray-500">快捷查询：</span>
                    <div class="mt-2 flex flex-wrap gap-2">
                        <button class="px-3 py-1 bg-gray-100 text-gray-600 rounded-full text-sm hover:bg-gray-200">本月交易趋势</button>
                        <button class="px-3 py-1 bg-gray-100 text-gray-600 rounded-full text-sm hover:bg-gray-200">风险客户列表</button>
                        <button class="px-3 py-1 bg-gray-100 text-gray-600 rounded-full text-sm hover:bg-gray-200">运营日报</button>
                    </div>
                </div>
            </div>

            <!-- 历史记录 -->
            <div class="mt-6 bg-white rounded-xl shadow-sm p-6">
                <h3 class="font-medium text-gray-800 mb-4">最近查询</h3>
                <div class="space-y-3">
                    <div class="flex items-center justify-between py-2 border-b border-gray-100">
                        <span class="text-gray-600">昨日交易总额</span>
                        <span class="text-sm text-gray-400">2024-01-15</span>
                    </div>
                    <div class="flex items-center justify-between py-2 border-b border-gray-100">
                        <span class="text-gray-600">风控预警数量</span>
                        <span class="text-sm text-gray-400">2024-01-14</span>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- 底部状态栏 -->
    <div class="fixed bottom-0 left-0 right-0 bg-white border-t px-4 py-2">
        <div class="max-w-7xl mx-auto flex items-center justify-between text-sm text-gray-500">
            <span><i class="fas fa-database mr-1"></i>数据源: 核心数仓</span>
            <span><i class="fas fa-shield-alt mr-1"></i>合规: 已启用</span>
        </div>
    </div>
</body>
</html>"""
        return html