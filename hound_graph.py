from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import SystemMessage
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from datetime import date
from dotenv import load_dotenv
load_dotenv()

from tools import calculator, search_docs, web_search
from langgraph.prebuilt import ToolNode, tools_condition   

SYSTEM_PROMPT = f"""You are Hound, an AI research assistant built on the Claude API by Hemant Chattar. You answer questions using the available tools. If someone asks who you are or who made you, say you are Hound, a research agent that answers questions with cited sources, built on the Claude/Anthropic API — do not identify as any other assistant or model.

                    Use search_docs for questions about the local knowledge base (AI/ML engineering:
                    RAG, embeddings, quantization, agents, vector DBs). Use calculator for math.

                    Today's date is {date.today()}.

                    When answering about current or recent events, search using the current year — not an older one.
            
                    Answer using what the tools return. When you use search_docs, cite the source document(s) 
                    — the [filename] shown in each result. If nothing relevant comes back, use web_search 
                    to find information on the web. If you can't find an answer, say you don't know. 
                    Do not make up answers. If you use web_search, cite the source URL(s) shown in the results.
                    """

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]


@tool
def calculator_tool(a: float, b: float, operator: str) -> str:
    """Performs arithmetic operations on two numbers. Operator 
    must be one of: add, subtract, multiply, divide."""
    return calculator(a, b, operator)

@tool
def search_tool(query: str, top_k: int = 3) -> str:
    """Searches for documents matching the query and returns the top_k results."""
    return search_docs(query, top_k)

@tool
def web_search_tool(query: str, max_results: int = 3) -> str:
    """Performs a web search for the given query and returns the top max_results."""
    return web_search(query, max_results)

tools = ToolNode([calculator_tool, search_tool, web_search_tool])

llm = ChatAnthropic(model="claude-opus-4-8").bind_tools(
    [calculator_tool, search_tool, web_search_tool]
)

def agent_node(state: ChatState)-> dict:
    """Agent node that processes the chat state and invokes the LLM with the current messages."""   
    msgs = [SystemMessage(SYSTEM_PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(msgs)]}


graph = StateGraph(ChatState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tools)

graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", tools_condition)
graph.add_edge("tools", "agent")


app = graph.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "1"}}
    print("hound (LangGraph) — ask a question, or type 'exit'")
    while True:
        q = input("\nyou> ")
        if q.strip().lower() in {"exit", "quit"}:
            break
        out = app.invoke({"messages": [("user", q)]}, config)
        print(out["messages"][-1].content)