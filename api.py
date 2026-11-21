from fastapi import FastAPI
from pydantic import BaseModel
import re
from hound_graph import app as agent_app

from fastapi.responses import FileResponse

app = FastAPI()

class Query(BaseModel):
    question: str
    session_id: str

def extract_sources(answer: str) -> list[str]:
    bracketed = re.findall(r"\[([^\]]+)\]", answer)
    urls = re.findall(r"https?://\S+", answer)
    return list(dict.fromkeys(bracketed + urls))

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/ask")
def ask_endpoint(query: Query):
    config = {"configurable": {"thread_id": query.session_id}}
    result = agent_app.invoke({"messages": [("user", query.question)]}, config)
    answer = result["messages"][-1].content
    return {"answer": answer, "sources": extract_sources(answer)}
