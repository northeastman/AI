# 一、安装 Homebrew （包管理器）
### 1. 安装 brew 
```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
### 2. Run these commands in your terminal to add Homebrew to your PATH: 
```
echo >> /Users/sunjiajun/.zprofile
echo 'eval "$(/opt/homebrew/bin/brew shellenv zsh)"' >> /Users/sunjiajun/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv zsh)"
```

# 二、安装 Docker
### Docker 重要的核心模块 docker cli 、docker socket 、docker引擎
### colima 为 docker 提供 linux 运行环境
### 1. 安装 colima、docker、docker-compose、docker-buildx
```
# 安装 colima、docker、docker-compose、docker-buildx
# Docker Buildx 是 Docker 官方推出的一个 CLI 插件，可以把它理解为 docker build 命令的“增强版”。它的核心价值在于解锁了新一代 Docker 构建引擎（BuildKit）的全部潜力。
brew install colima docker docker-compose docker-buildx
```
- 注意：
这时候还没有启动Colima，在没有启动Colima时运行docker ps会出现下面的问题：\
failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct and if the daemon is running: dial unix /var/run/docker.sock: connect: no such file or directory \
可以看到 docker cli 运行时会通过 docker socket 链接 docker引擎
### 2. 配置
### 配置 Colima
```
# 1.1. 启动 Colima 时，需要先下载一个 Linux 虚拟机的磁盘镜像文件（colima start 时，会自动下载，但网络不好也可以手动下载，但要注意在启动时需要指定镜像文件位置。我用自动下载的方式安装的。）
curl --http1.1 -LO https://ghfast.top/https://github.com/abiosoft/colima-core/releases/download/v0.10.1/ubuntu-24.04-minimal-cloudimg-arm64-docker.qcow2
mkdir -p ~/.colima/_dist
mv ./ubuntu-24.04-minimal-cloudimg-arm64-docker.qcow2 ~/.colima/_dist/

# 1.2. 启动 Colima ，需要手动启动它才能使用 Docker 命令（为了节约资源我选择第二种方式）
brew services start colima # （开机自启方式）
colima start --very-verbose -f # 占用终端启动，关闭终端会关闭colima
```
### 配置 Docker
```
# 2. 配置 Docker Compose 插件（复制整段命令到终端执行）
# 如果文件已存在，先备份
cp ~/.docker/config.json ~/.docker/config.json.bak
# 修改配置文件
# (1) 保证 docker socket 可用
# (2) 保证 docker compose 可用， 配置 Docker CLI 以发现 buildx 插件
cat > ~/.docker/config.json << EOF
{
  "auths": {},
  "currentContext": "colima", 
  "cliPluginsExtraDirs": [
    "/opt/homebrew/lib/docker/cli-plugins"
  ]
}
EOF
```
```
# 3. 验证是否成功
docker --version
docker compose version
docker buildx version
```
### 配置 Colima 虚拟机
```
# 4. 提升 Colima 虚拟机配置
# 修改 ~/.colima/default/colima.yaml 以下内容
cpu: 4
memory: 8
```
### 配置 Colima 虚拟机的镜像源
```
# 5. 配置国内镜像源加速器
colima start --edit # 编辑 Colima 的配置文件，文件位置在 ~/.colima/default/colima.yaml
# 找到 docker: {} 这一行，将它替换为以下内容：(请注意：缩进是两个空格，请确保格式完全一致。配置完重启 Colima)
docker:
  registry-mirrors:
    - https://docker.xuanyuan.me/
```
### 启动容器测试
```
# 6. 启动容器测试
docker run hello-world # 首次运行需要下载镜像，所以在上一步配置镜像源
```
