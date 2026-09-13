
# ========== 第二步：用 LangChain 定义“工具”和“提示词” ==========
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

@tool
def search_web(query: str) -> str:
    """搜索网络获取信息。输入应为搜索查询。"""
    # 实际项目中接入 Tavily / SerpAPI 等
    return f"[搜索结果] 关于 '{query}' 的信息：这是一个模拟的搜索结果。"

# 两个 Prompt：一个用于“判断是否需要深入”，一个用于“总结”
judge_prompt = ChatPromptTemplate.from_messages([
    ("system", "判断以下研究主题是否需要更深入的搜索。只回答 'yes' 或 'no'。"),
    ("user", "主题：{topic}\n已有信息：{context}")
])

summary_prompt = ChatPromptTemplate.from_messages([
    ("system", "基于以下信息，用中文给出简洁、准确的研究总结。"),
    ("user", "研究主题：{topic}\n收集到的信息：{context}")
])

model = ChatOpenAI(
    model="deepseek-v4-flash",          # 改成 Flash 模型名
    api_key="sk-c7f5168c0d4d413d90664d1fe7b91797",
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek 的 API 地址
    temperature=0
)

# 用 LCEL 组合成可复用的链
judge_chain = judge_prompt | model
summary_chain = summary_prompt | model

# ========== 第三步：用 LangGraph 编排“研究 → 判断 → 总结”流程 ==========
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END

class ResearchState(TypedDict):
    topic: str
    context: str          # 累积的搜索信息
    needs_deeper: bool    # 是否需要深入搜索
    summary: str          # 最终总结

def search_node(state: ResearchState):
    result = search_web.invoke(state["topic"])
    return {"context": state.get("context", "") + "\n" + result}

def judge_node(state: ResearchState):
    response = judge_chain.invoke({
        "topic": state["topic"],
        "context": state["context"]
    })
    return {"needs_deeper": "yes" in response.content.lower()}

def deepen_node(state: ResearchState):
    # 用更具体的关键词再搜一次
    result = search_web.invoke(f"{state['topic']} 详细 最新")
    return {"context": state["context"] + "\n" + result, "needs_deeper": False}

def summarize_node(state: ResearchState):
    response = summary_chain.invoke({
        "topic": state["topic"],
        "context": state["context"]
    })
    return {"summary": response.content}

# 构建图
workflow = StateGraph(ResearchState)
workflow.add_node("search", search_node)
workflow.add_node("judge", judge_node)
workflow.add_node("deepen", deepen_node)
workflow.add_node("summarize", summarize_node)

workflow.add_edge(START, "search")
workflow.add_edge("search", "judge")

# 条件边：如果判断需要深入 → 走 deepen；否则直接 summarize
workflow.add_conditional_edges(
    "judge",
    lambda state: "deepen" if state["needs_deeper"] else "summarize",
    {"deepen": "deepen", "summarize": "summarize"}
)
workflow.add_edge("deepen", "summarize")  # 深入搜索后也进入总结
workflow.add_edge("summarize", END)

graph = workflow.compile()

# ========== 第四步：用 Langfuse 接入追踪 ==========

from langfuse.langchain import CallbackHandler

langfuse_handler = CallbackHandler(
    public_key="sk-lf-0539ed03-8c7e-4df2-ac7e-e9c7c0fa95ef",
    secret_key="sk-lf-0539ed03-8c7e-4df2-ac7e-e9c7c0fa95ef",
    host="https://cloud.langfuse.com"
)

result = graph.invoke(
    {"topic": "2026年 AI Agent 的发展趋势"},
    config={"callbacks": [langfuse_handler]}
)

print(result["summary"])