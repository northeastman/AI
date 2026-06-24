# 一、设置HTTP/HTTPS代理（将端口号替换成你代理软件的实际端口，如 7890），只对当前终端窗口有效
### 网络代理和镜像源不一样，镜像源只负责在下载 docker image 时使用，而网络代理可以在下载任何包时保证网络的连通性。
### 网络连通 + 镜像服务器（镜像源） 两者都正常才能正常下载镜像，所以两者都是重要的。
### 网络代理有宿主机的代理和虚拟机的代理两种（我只配置了是 [宿主机的代理] 和 [虚拟机的镜像源]）
```
# 配置的是宿主机的代理
export https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890 all_proxy=socks5://127.0.0.1:7890
```
```
# 配置虚拟机的代理需要编辑~/.colima/default/colima.yaml
env:
  HTTP_PROXY: http://127.0.0.1:7890
  HTTPS_PROXY: http://127.0.0.1:7890
  NO_PROXY: localhost,127.0.0.1
```


# 二、部署 OpenClaw
OpenClaw 的 git 网址： https://github.com/openclaw/openclaw
### # 1. 下载 OpenClaw 源码
```
git clone https://github.com/openclaw/openclaw.git
cd ./openclaw
```
### 2. 将本地仓库切换到稳定版本
```
git branch v2026.4.14 
git checkout v2026.4.14
```
### 3. 使用sh脚本安装OpenClaw
```
# 这个过程会先构建镜像，然后使用 openclaw-cli 容器进行配置，然后使用 openclaw-getway 容器运行 getway 和 agent 。这两个容器使用的镜像是相同的，挂在的目录也是相同的。
OPENCLAW_GATEWAY_BIND=loopback OPENCLAW_CONFIG_DIR=./.openclaw OPENCLAW_WORKSPACE_DIR=./.openclaw/workspace ./docker-setup.sh # 也可以使用 OPENCLAW_IMAGE 参数，设置镜像。如果没有设置 OPENCLAW_IMAGE ，则使用源码构建镜像

# 注意：执行完 .sh 脚本后，就已经启动了 openclaw-getway
```
### 请求 http://127.0.0.1:18789/ 进行测试，但由于网络配置访问不到服务，所以下面需要配置 openclaw-gatway
### 4. 配置 openclaw-getway
```
# 配置网络，修改 openclaw/.env 配置文件
OPENCLAW_GATEWAY_BIND=lan # loopback : 只能在本机（容器内）访问。lan : 可以在本机（容器内）和相同局域网内访问。0.0.0.0 : 可以在任何网络访问

# 跳过访问来源校验（openclaw-cli 和 openclaw-getway 的挂在目录是相同的，所以使用 openclaw-cli 进行配置后，可以在 openclaw-getway 中使用）
docker compose -f docker-compose.yml run --rm openclaw-cli config set gateway.controlUi.allowedOrigins '["*"]' --strict-json

# 跳过设备校验
docker compose -f docker-compose.yml run --rm openclaw-cli config set gateway.controlUi.dangerouslyDisableDeviceAuth true
```
### 5. 后台启动 openclaw-getway
```
# 上一步已经生成好镜像了，不需要再重复执行.sh了。
docker compose up -d # 此命令可以启动，也可以重启（使用 .env 中的参数运行的）
```
# 三、docker compose 相关命令
```
# 查看日志
docker compose logs -f
# 此命令用于停止容器并彻底清理环境和容器运行记录
docker compose down
```
# 四、如何停止运行 openclaw
- 只停止 openclaw 容器，不停止 Colima 虚拟机
- 停止 Colima 虚拟机，同时 openclaw 容器会一起停止。当再次启动 Colima 虚拟机时，openclaw 容器的状态会恢复。

查看版本号：\
![alt text](images/image.png)
