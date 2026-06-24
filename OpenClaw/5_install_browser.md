# 使用 openclaw 操控浏览器
### 由于 openclaw 所在容器是命令行系统，没有操作浏览器图形界面的能力，所以需要先安装浏览器
### 安装浏览器有两种方式
### 1. 在 openclaw getway 所在容器直接安装
### 2. 在 openclaw getway 所在容器中使用 sandbox 安装

# 方式一：在 openclaw getway 所在容器直接安装
### 1. 在镜像里新增apt包，注意这会重新生成新的镜像
```
OPENCLAW_GATEWAY_BIND=loopback OPENCLAW_CONFIG_DIR=./.openclaw OPENCLAW_WORKSPACE_DIR=./.openclaw/workspace \
OPENCLAW_DOCKER_APT_PACKAGES='ca-certificates chromium curl fonts-liberation fonts-noto-cjk fonts-noto-color-emoji git jq novnc  python3 socat websockify x11vnc xvfb' \
./docker-setup.sh 
```
### 2. 配置浏览器，在 .openclaw/openclaw.json 中配置
```
"browser": {
    "enabled": true,
    "headless": true,
    "noSandbox": true,
    "defaultProfile": "openclaw"
  }
```
### 重启容器
### 这里再次启动 openclaw 时，一定要记住配置 OPENCLAW_GATEWAY_BIND=lan，否则浏览器不能访问openclaw，但飞书可以正常访问。
### 飞书可以访问是因为：飞书插件 和 openclaw 都在容器内，所以飞书可以通过飞书插件访问 openclaw。
### 浏览器在容器外，所以在 OPENCLAW_GATEWAY_BIND=loopback 模式下不能访问
### 3. 在 openclaw 后台界面，选择代理，打开UI browser 并保存
