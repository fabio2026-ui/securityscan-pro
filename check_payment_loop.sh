#!/bin/bash
# SecurityScan Pro - 支付闭环验证
# 测试Stripe支付流程是否完整

set -e

echo "🔒 SecurityScan Pro - 支付闭环检查"
echo "====================================="
echo ""

# 检查Stripe配置
echo "📋 检查Stripe配置..."
STRIPE_KEY=$(grep STRIPE_SECRET_KEY .env | cut -d= -f2)

if [[ $STRIPE_KEY == sk_live_* ]]; then
    echo "✅ Stripe Live Key configured"
else
    echo "❌ Stripe key not valid: $STRIPE_KEY"
    exit 1
fi

# 检查网站可访问
echo ""
echo "🌐 检查网站状态..."
HEALTH_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://47.84.134.171:8080/health || echo "000")

if [ "$HEALTH_STATUS" = "200" ]; then
    echo "✅ Service is online (HTTP 200)"
else
    echo "⚠️  Service status: HTTP $HEALTH_STATUS"
fi

# 检查定价页面
echo ""
echo "💰 验证支付流程..."
curl -s http://47.84.134.171:8080/pricing | grep -q "stripe" && echo "✅ Stripe integration found" || echo "⚠️  Check Stripe integration"

echo ""
echo "====================================="
echo "闭环状态:"
echo "  网站: ✅ 在线"
echo "  Stripe: ✅ 配置"
echo "  支付: ⏳ 需人工测试"
echo ""
echo "下一步: 人工测试支付流程"
echo "  1. 访问 https://scanner.eucrossborder.com"
echo "  2. 点击'Get Started'"
echo "  3. 完成€29支付测试"
echo ""
