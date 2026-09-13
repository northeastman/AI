from rich import print as rprint

import os
import requests
from typing import Annotated, TypedDict
from dotenv import load_dotenv

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# 对于 Langfuse v3.x + LangChain 集成
from langfuse.langchain import CallbackHandler
LANGFUSE_SECRET_KEY="sk-lf-9fcfe5cf-64ff-4e98-8c97-693f68966952"
LANGFUSE_PUBLIC_KEY="pk-lf-f854d667-7927-4039-b816-276c130c7ca1"
LANGFUSE_BASE_URL="https://cloud.langfuse.com"
os.environ["LANGFUSE_PUBLIC_KEY"] = LANGFUSE_PUBLIC_KEY
os.environ["LANGFUSE_SECRET_KEY"] = LANGFUSE_SECRET_KEY
os.environ["LANGFUSE_HOST"] = LANGFUSE_BASE_URL # 如果是自部署，填写你的地址
langfuse_handler = CallbackHandler()

load_dotenv()

# ========== 1. 用 @tool 包装真实 REST API ==========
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

# ========== 2. 初始化 LLM 并绑定工具 ==========
# 用 OpenAI（也可以换成 ChatDeepSeek、ChatGroq 等）
model = ChatOpenAI(
    model="deepseek-v4-flash",          # 改成 Flash 模型名
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek 的 API 地址
    temperature=0
)
model_with_tools = model.bind_tools(tools)


# ========== 3. 定义 LangGraph State ==========
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    approved: bool

# ========== 4. 定义节点 ==========
def llm_node(state: AgentState):
    """LLM 决策节点：判断是否需要调用工具，或直接回答。"""
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: AgentState) -> str:
    """条件边：判断是否继续调用工具。"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END

# ========== 5. 构建图 ==========
workflow = StateGraph(AgentState)

workflow.add_node("llm", llm_node)
workflow.add_node("tools", ToolNode(tools))  # ToolNode 自动执行工具调用

workflow.add_edge(START, "llm")
# workflow.add_edge("llm", END)
workflow.add_conditional_edges("llm", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "llm")  # 工具执行完后回到 LLM

# 关键：编译时挂上 checkpointer
checkpointer = MemorySaver()
graph = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["tools"]   # 在 tools 节点前暂停
)

# ========== 6. 运行真实查询 ==========
q = "日本的首都是哪里？人口多少？"
print(f"\n{'='*60}")
print(f"用户：{q}")
result = graph.invoke(
    {"messages": [HumanMessage(content=q)]},
    config={"callbacks": [langfuse_handler]}
)
final = result["messages"][-1]
print(f"Agent：{final.content}")

q = "把 100 美元换算成欧元"
print(f"\n{'='*60}")
print(f"用户：{q}")
config = {
    "configurable": {"thread_id": "user-123"}, # 跑到 tools 节点前会自动暂停
    "callbacks": [langfuse_handler]
}
result = graph.invoke(
    {"messages": [HumanMessage(content=q)]},
    config=config
)

# 返回 StateSnapshot
final = result["messages"][-1]
print(f"Agent：{final.content}")

# 你可以查看当前状态
state = graph.get_state(config)
rprint(state)

# 人工审核：假设审核通过
graph.update_state(config, {"approved": True})

# 从断点继续执行
result = graph.invoke(None, config)   # 这次会执行 approval -> report
final = result["messages"][-1]
print(f"Agent：{final.content}")

if __name__ == "__main__":
    queries = [
        "日本的首都是哪里？人口多少？",
        "把 100 美元换算成欧元",
        "GitHub 用户 hwchase17 有多少粉丝？",
    ]

    for q in queries:
        print(f"\n{'='*60}")
        print(f"用户：{q}")
        result = graph.invoke({"messages": [HumanMessage(content=q)]})
        final = result["messages"][-1]
        print(f"Agent：{final.content}")