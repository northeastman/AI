# 大模型应用
### LLM 本身只能完成每次的对话，并不会记住你之前问的任何问题。目前所有的大模型应用基本都集成了很多附加功能，才会让你感觉很智能。
### 1. 基本架构：前端（CLI/浏览器/飞书/钉钉等） + Agents + LLM
### 2. 常见的 Agent :
- Agent Chat \
  主要集成了一些记忆功能、上下文功能.\
  记忆功能：在历史对话中不断增加新对话，也可以每个 session 的对话独立落库。\
  上下文：由于 LLM 接受的输入长度有限制，所以需要在每个 session 中提炼上下文。可以选取 top_k，也可以蒸馏历史对话，还可以通过数据库查询历史对话。\
  RAG 可以实现很强的记忆功能。RAG 需要建立知识向量库，然后每次从向量数据库中检索出和问题最相近的内容，将问题+检索内容一起传给大模型，大模型再给出结果。
- Agent \
  这种除了基本的记忆，还会带有很多其他功能，比如：文件操作（文件的增删改查等）、调用api（搜索、查询天气、查询地图等）、Skills、MCP等。
# 配置 openclaw 的 channel 
# 一、配置飞书
### 1. 安装飞书插件
```
# 在执行安装命令时，加上 --dangerously-force-unsafe-install 标志，强制 OpenClaw 继续安装。
docker compose -f docker-compose.yml run --rm openclaw-cli plugins install @openclaw/feishu --dangerously-force-unsafe-install
```
### 2. 创建机器人（在飞书开放平台操作）
- 创建应用
- 添加机器人
- 开通权限
```
{
  "scopes": {
    "tenant": [
      "aily:file:read",
      "aily:file:write",
      "application:application.app_message_stats.overview:readonly",
      "application:application:self_manage",
      "application:bot.menu:write",
      "cardkit:card:read",
      "cardkit:card:write",
      "contact:user.employee_id:readonly",
      "corehr:file:download",
      "event:ip_list",
      "im:chat.access_event.bot_p2p_chat:read",
      "im:chat.members:bot_access",
      "im:message",
      "im:message.group_at_msg:readonly",
      "im:message.p2p_msg:readonly",
      "im:message:readonly",
      "im:message:send_as_bot",
      "im:resource"
    ],
    "user": [
      "aily:file:read",
      "aily:file:write",
      "im:chat.access_event.bot_p2p_chat:read"
    ]
  }
}
```
- 配置事件与回调
- 应用发布
### 3. 在 openclaw 中配置飞书
```
# 进入配置界面进行配置
docker compose -f docker-compose.yml run --rm openclaw-cli config
```
