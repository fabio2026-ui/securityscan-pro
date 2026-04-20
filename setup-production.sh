#!/bin/bash
# SecurityScan Pro - 生产环境部署脚本
# 使用方法: ./setup-production.sh

set -e

echo "🚀 SecurityScan Pro 生产环境部署"
echo "=================================="

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查root权限
if [ "$EUID" -ne 0 ]; then 
   echo -e "${RED}请使用 sudo 运行此脚本${NC}"
   exit 1
fi

# 检查必需文件
echo "🔍 检查配置文件..."
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}创建 .env 配置文件...${NC}"
    cat > .env << 'EOF'
# Stripe配置 (从 https://dashboard.stripe.com/apikeys 获取)
STRIPE_SECRET_KEY=sk_live_your_secret_key_here
STRIPE_PUBLISHABLE_KEY=pk_live_your_publishable_key_here

# 域名配置
DOMAIN=yourdomain.com

# 可选: PostgreSQL数据库 (默认使用内存存储)
# DATABASE_URL=postgresql://user:pass@localhost/securityscan
EOF
    echo -e "${RED}⚠️  请编辑 .env 文件，填入你的Stripe密钥和域名${NC}"
    echo "   然后重新运行此脚本"
    exit 1
fi

# 加载环境变量
source .env

# 验证配置
if [ "$STRIPE_SECRET_KEY" = "sk_live_your_secret_key_here" ] || [ -z "$STRIPE_SECRET_KEY" ]; then
    echo -e "${RED}❌ 错误: 请在 .env 文件中配置 STRIPE_SECRET_KEY${NC}"
    exit 1
fi

if [ "$DOMAIN" = "yourdomain.com" ] || [ -z "$DOMAIN" ]; then
    echo -e "${RED}❌ 错误: 请在 .env 文件中配置 DOMAIN${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 配置检查通过${NC}"
echo "   域名: $DOMAIN"
echo "   Stripe: ${STRIPE_SECRET_KEY:0:10}..."

# 安装依赖
echo ""
echo "📦 安装依赖..."
apt-get update -qq
apt-get install -y -qq docker.io docker-compose nginx certbot python3-certbot-nginx curl

# 启动Docker
systemctl enable docker
systemctl start docker

# 配置Nginx
echo ""
echo "🔧 配置Nginx..."
sed -i "s/YOUR_DOMAIN/$DOMAIN/g" nginx.conf
sed -i "s/server_name _;/server_name $DOMAIN;/g" nginx.conf

# 获取SSL证书
echo ""
echo "🔒 获取SSL证书..."
if [ ! -d "/etc/letsencrypt/live/$DOMAIN" ]; then
    echo "   正在申请Let's Encrypt证书..."
    certbot certonly --standalone --agree-tos --no-eff-email -d "$DOMAIN" --non-interactive
    echo -e "${GREEN}✅ SSL证书获取成功${NC}"
else
    echo -e "${GREEN}✅ SSL证书已存在${NC}"
fi

# 构建并启动
echo ""
echo "🐳 构建Docker镜像..."
docker-compose -f docker-compose.prod.yml build --no-cache

echo ""
echo "🚀 启动服务..."
docker-compose -f docker-compose.prod.yml up -d

# 等待服务启动
echo ""
echo "⏳ 等待服务启动..."
sleep 10

# 健康检查
echo ""
echo "🔍 健康检查..."
for i in {1..10}; do
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        echo -e "${GREEN}✅ 后端服务运行正常${NC}"
        break
    fi
    if [ $i -eq 10 ]; then
        echo -e "${RED}❌ 后端服务启动失败${NC}"
        docker-compose -f docker-compose.prod.yml logs
        exit 1
    fi
    echo "   等待中... ($i/10)"
    sleep 2
done

# 配置防火墙
echo ""
echo "🔥 配置防火墙..."
ufw allow 80/tcp 2>/dev/null || true
ufw allow 443/tcp 2>/dev/null || true

# 设置自动续期
echo ""
echo "🔄 设置SSL自动续期..."
(crontab -l 2>/dev/null; echo "0 3 * * * certbot renew --quiet && docker-compose -f /root/securityscan-pro/docker-compose.prod.yml restart nginx") | crontab -

echo ""
echo "=================================="
echo -e "${GREEN}✅ 部署完成!${NC}"
echo "=================================="
echo ""
echo "🌐 访问地址:"
echo "   https://$DOMAIN"
echo ""
echo "📊 管理命令:"
echo "   查看日志: docker-compose -f docker-compose.prod.yml logs -f"
echo "   停止服务: docker-compose -f docker-compose.prod.yml down"
echo "   重启服务: docker-compose -f docker-compose.prod.yml restart"
echo ""
echo "💰 Stripe Dashboard:"
echo "   https://dashboard.stripe.com"
echo ""
echo "=================================="

# 显示服务状态
docker-compose -f docker-compose.prod.yml ps
