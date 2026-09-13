# ===================== OpenAI 库 的使用方式 =====================
from openai import OpenAI
root_client = OpenAI(
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",  # 替换成你的 Key
    base_url="https://api.deepseek.com"  # DeepSeek 的 Base URL[reference:6][reference:7]
)
client = root_client.chat.completions
response = client.create(
    model="deepseek-v4-flash",  # 模型 ID[reference:8][reference:9]
    messages=[
        {"role": "system", "content": "你是一个助手"},
        {"role": "user", "content": "你好"}
    ]
)
result = response.choices[0].message.content




# ===================== LangChain 库 的使用方式 =====================
import requests
from langchain_openai import ChatOpenAI
from langchain_openai.chat_models.base import BaseChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个助手"),
    MessagesPlaceholder("history"),
    ("human", "{input}")
])

model = ChatOpenAI(
    model="deepseek-v4-flash",          # 改成 Flash 模型名
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek 的 API 地址
    temperature=0
)

chain = prompt | model

chain.invoke({
    "history": [],
    "input": "今天天气如何"
})

# ===================== LangChain 库的 Funtion Call =====================
@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """进行货币汇率换算。参数：amount（金额）、from_currency（源货币代码，如 USD）、to_currency（目标货币代码，如 EUR）。"""
    url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
    resp = requests.get(url, timeout=10)
    if resp.status_code != 200:
        return f"汇率查询失败，状态码：{resp.status_code}"
    rates = resp.json().get("rates", {})
    rate = rates.get(to_currency.upper())
    if rate is None:
        return f"不支持的货币代码：{to_currency}"
    converted = amount * rate
    return f"{amount} {from_currency.upper()} = {converted:.2f} {to_currency.upper()}（汇率：1 {from_currency.upper()} = {rate} {to_currency.upper()}）"

@tool
def get_github_user(username: str) -> str:
    """查询 GitHub 用户的公开信息（姓名、公开仓库数、粉丝数、关注数）。输入为 GitHub 用户名。"""
    url = f"https://api.github.com/users/{username}"
    resp = requests.get(url, timeout=10)
    if resp.status_code != 200:
        return f"查询失败，状态码：{resp.status_code}，用户可能不存在。"
    data = resp.json()
    return (f"GitHub 用户 {data.get('login')}：姓名 {data.get('name', '未公开')}，"
            f"公开仓库 {data.get('public_repos', 0)} 个，粉丝 {data.get('followers', 0)}，"
            f"关注 {data.get('following', 0)}。")

tools = [convert_currency, get_github_user]

model = ChatOpenAI(
    model="deepseek-v4-flash",          # 改成 Flash 模型名
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek 的 API 地址
    temperature=0
)
model = model.bind_tools(tools)

result = model.invoke([HumanMessage(content="把 100 美元换算成欧元")])

result.tool_calls



# ===================== LangChain 库 的内部原理 =====================
'''
流程是：

prompt.invoke(input) → 每个消息模板独立渲染变量, 得到 ChatPromptValue (SystemMessage / HumanMessage / AIMessage 等对象)

model.invoke(prompt_value) → ChatPromptValue 传给 model

ChatModel 自动调用 prompt_value.to_messages()，拿到 list[BaseMessage]

model._get_request_payload(list_BaseMessage) → ChatOpenAI / ChatDeepSeek 再把 BaseMessage 转成 API 需要的 messages 数组

client.create(**payload) → 发送请求

OpenAI 返回结果，LangChain 将返回结果处理成 AIMessage
'''

# 单轮对话
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个助手"),
    MessagesPlaceholder("history"),
    ("human", "{input}")
])

pv = prompt.invoke({
    "history": [
        
    ],
    "input": "今天天气如何"
})

print(pv)
print(pv.to_messages())
print(pv.to_string())

# 多轮对话时，历史消息数量不固定，这时用 MessagesPlaceholder
pv = prompt.invoke({
    "history": [
        HumanMessage(content="你好"),
        AIMessage(content="你好！有什么可以帮你？")
    ],
    "input": "今天天气如何"
})

print(pv)
print(pv.to_messages())
print(pv.to_string())

model = ChatOpenAI(
    model="deepseek-v4-flash",          # 改成 Flash 模型名
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek 的 API 地址
    temperature=0
)

model.invoke(pv)

list_BaseMessage = pv.to_messages()

payload = model._get_request_payload(list_BaseMessage)

response = client.create(**payload)



