# 什么时候有必要（甚至必须）配置 HTTPS？（配置后可以保证 openclaw 服务可以使用 https 协议访问。）
1. 服务需要被其他设备访问（局域网或公网）
例如：手机测试、同事联调、通过路由器端口映射对外提供服务。

此时流量会经过网络（即使是局域网，也可能存在 ARP 欺骗、恶意 Wi-Fi 等风险），HTTPS 可以防止中间人攻击、窃听和篡改。

2. 涉及用户登录、密码、token、支付等敏感信息
明文传输任何凭据都是严重的安全隐患。现代浏览器也会对非 HTTPS 的密码输入框发出警告。

3. 需要使用现代浏览器的高级功能
如 Service Worker（PWA 必备）、Geolocation API、WebUSB、Clipboard API 等，浏览器通常要求必须在 HTTPS（或 localhost）下才能使用。

注：localhost 通常被浏览器视为“安全上下文”，即使没有 HTTPS 也能使用部分功能。但一旦通过 IP（如 192.168.1.100）访问，就必须有 HTTPS。

4. 避免浏览器“不安全”警告
非 HTTPS 的页面在地址栏会显示“不安全”，影响用户体验和信任度（尤其是面向普通用户的产品）。

# 一、在 docker compose 中添加 nginx 服务
### 在 openclaw/docker-compose.yml 中添加如下内容
```
nginx:
  image: nginx:1.27-alpine
  container_name: openclaw-proxy-nginx
  restart: unless-stopped
  ports:
    - "8080:80"
    - "8443:443"
  depends_on:
    - openclaw-gateway
  volumes:
    - ./.nginx/nginx.conf:/etc/nginx/conf.d/default.conf:ro
    - ./.nginx/certs:/etc/nginx/certs:ro
```

# 二、配置证书
### 1. 创建证书
### 在 openclaw 目录执行以下命令
```
mkdir -p ./.nginx/certs
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout ./.nginx/certs/privkey.pem \
  -out ./.nginx/certs/fullchain.pem \
  -subj "/CN=localhost"
```
### 2. 创建 nginx 配置
### 在 openclaw/.nginx/nginx.conf 中添加如下内容
```
map $http_upgrade $connection_upgrade {
  default upgrade;
  '' close;
}

server {
  listen 80;
  server_name _;
  return 301 https://$host$request_uri;
}

server {
  listen 443 ssl;
  server_name _;

  # Mount certs into /etc/nginx/certs from docker-compose
  ssl_certificate /etc/nginx/certs/fullchain.pem;
  ssl_certificate_key /etc/nginx/certs/privkey.pem;
  ssl_protocols TLSv1.2 TLSv1.3;
  ssl_prefer_server_ciphers on;

  location / {
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection $connection_upgrade;
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;

    proxy_pass http://host.docker.internal:18789;
  }
}
```
