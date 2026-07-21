import rag
from functools import cache


def calculator(a: float, b:float, operator: str) -> str:
    if operator == "add":
        result = a + b
    elif operator == "subtract":
        result = a - b
    elif operator == "multiply":
        result = a * b
    elif operator == "divide":
        if b != 0:
            result = a / b
        else:
            result = "Error: Division by zero is not allowed."
    else:
        result = f"unknown operator {operator}"
    return str(result)

CALCULATOR_TOOL ={
    "name": "calculator",
    "description": "performs mathematical operation on two numbers and returns the result",
    "input_schema": {
        "type": "object",
        "properties":{
            "a": {"type": "number","description": "first input"},
            "b": {"type": "number","description": "second input"},
            "operator":{
                "type": "string",
                "enum": ["add", "subtract", "multiply", "divide"],
                "description":"which mathematical operation to perform"
            } 
        },
        "required":["a", "b", "operator"]
    }
}

@cache
def get_collection():
    return rag.build_index()


def search_docs(query: str,top_k: int=3) -> str:
    
    collection = get_collection()
    similar_chunks = collection.query(
        query_embeddings=rag.query_embedding(query),
        n_results=top_k,
        include=["documents", "metadatas"]
    )
    docs = similar_chunks['documents'][0]
    metas = similar_chunks['metadatas'][0]

    lines = [f"[{meta['source']}] {doc}" for doc, meta in zip(docs, metas)]
    return "\n\n".join(lines)

SEARCH_TOOL = {
    "name": "search_docs",
    "description": "searches for relevant documents based on a query and returns the top_k results",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "the query to search for"},
             },
             "required": ["query"],
        },
        
    }

def web_search(query: str, max_results: int=3) -> str:
    try:
        response = rag.tavily_client.search(query, top_k=max_results)
        if not response["results"]:
            return "No results found."
        title = response["results"][0]["title"] 
        url = response["results"][0]["url"]
        content = response["results"][0]["content"]

        return f"Title: {title}\tURL: {url} \n Content: {content}"
    except Exception as e:
        return f"Error occurred while searching: {e}"
    
WEB_SEARCH_TOOL = {
    "name": "web_search",
    "description": "searches the web for relevant information based on a query and returns the top_k results",
    "input_schema": {
        "type": "object",
        "properties": {
            "query" : {"type": "string", "description": "the query to search for"},
        },
        "required": ["query"],
    },
}