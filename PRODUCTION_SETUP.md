# SecurityScan Pro - 生产环境配置指南
**目标**: 30分钟内完成上线配置

---

## 步骤1: Stripe配置 (5分钟)

### 1.1 注册Stripe账号
1. 访问 https://dashboard.stripe.com/register
2. 用邮箱注册（不需要公司，个人也可）
3. 完成邮箱验证

### 1.2 获取API密钥
1. 进入 Developers → API keys
2. 复制 **Publishable key** (pk_live_...)
3. 复制 **Secret key** (sk_live_...)

### 1.3 创建产品
1. 进入 Products
2. 创建两个产品:
   - Pro Plan: €29/月
   - Enterprise Plan: €99/月
3. 复制价格ID (price_...)

---

## 步骤2: 域名配置 (10分钟)

### 2.1 购买域名
推荐:
- Namecheap (€10-15/年)
- Cloudflare (€10/年)
- Porkbun (便宜)

建议域名:
- securityscan.pro
- codescan.io
- secureaudit.app

### 2.2 DNS配置
添加A记录:
```
Type: A
Name: @
Value: 你的服务器IP
TTL: Auto
```

---

## 步骤3: SSL证书 (5分钟)

使用Let's Encrypt免费证书:

```bash
# 安装certbot
sudo apt install certbot

# 生成证书
sudo certbot certonly --standalone -d yourdomain.com

# 证书位置
/etc/letsencrypt/live/yourdomain.com/fullchain.pem
/etc/letsencrypt/live/yourdomain.com/privkey.pem
```

---

## 步骤4: 部署 (10分钟)

### 4.1 配置环境变量

创建 `.env` 文件:
```bash
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
DOMAIN=https://yourdomain.com
```

### 4.2 更新docker-compose

```yaml
version: '3.8'

services:
  securityscan-pro:
    build: .
    container_name: securityscan-pro
    ports:
      - "8000:8000"
    environment:
      - STRIPE_SECRET_KEY=${STRIPE_SECRET_KEY}
      - STRIPE_PUBLISHABLE_KEY=${STRIPE_PUBLISHABLE_KEY}
    restart: unless-stopped
    
  nginx:
    image: nginx:alpine
    container_name: securityscan-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - securityscan-pro
    restart: unless-stopped
```

### 4.3 Nginx配置

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    location / {
        proxy_pass http://securityscan-pro:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4.4 启动

```bash
# 加载环境变量
export $(cat .env | xargs)

# 启动
docker compose -f docker-compose.prod.yml up -d
```

---

## 步骤5: 验证

1. 访问 https://yourdomain.com
2. 测试创建扫描
3. 测试支付流程
4. 检查Stripe Dashboard收款记录

---

## 完成后

你就有了一个可以收钱的代码安全扫描SaaS！

下一步：推广获客
