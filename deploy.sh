#!/bin/bash
# SecurityScan Pro 快速部署脚本

set -e

echo "🚀 SecurityScan Pro 部署脚本"
echo "=============================="

# 检查环境
echo "🔍 检查环境..."
command -v docker >/dev/null 2>&1 || { echo "❌ Docker未安装"; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "❌ Docker Compose未安装"; exit 1; }

# 检查Stripe密钥
if [ -z "$STRIPE_SECRET_KEY" ] || [ "$STRIPE_SECRET_KEY" = "sk_test_placeholder" ]; then
    echo "⚠️ 警告: STRIPE_SECRET_KEY未设置，将使用测试模式"
    echo "   如需真实收款，请设置: export STRIPE_SECRET_KEY=sk_live_..."
fi

# 构建和启动
echo "🔨 构建Docker镜像..."
docker compose build --no-cache

echo "🚀 启动服务..."
docker compose up -d

# 等待服务就绪
echo "⏳ 等待服务启动..."
sleep 5

# 健康检查
echo "🔍 健康检查..."
for i in {1..10}; do
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        echo "✅ 服务运行正常!"
        break
    fi
    echo "   等待中... ($i/10)"
    sleep 2
done

# 显示信息
echo ""
echo "=============================="
echo "✅ 部署完成!"
echo "=============================="
echo ""
echo "访问地址:"
echo "  - 本地: http://localhost:8000"
echo "  - 健康检查: http://localhost:8000/health"
echo ""
echo "管理命令:"
echo "  - 查看日志: docker compose logs -f"
echo "  - 停止服务: docker compose down"
echo "  - 重启服务: docker compose restart"
echo ""
echo "=============================="
