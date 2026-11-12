from fastapi import FastAPI
from pydantic import BaseModel
from hound import build_client, ask
import re

app = FastAPI()

client = build_client()

class Query(BaseModel):
    question: str

def extract_sources(answer: str) -> list[str]:
    bracketed = re.findall(r"\[([^\]]+)\]", answer)
    urls = re.findall(r"https?://\S+", answer)
    return list(dict.fromkeys(bracketed + urls))

@app.get("/")
def read_root():
    return {"message": "Hound - an AI research agent that answers questions with cited sources. POST your question to /ask, or explore the API at /docs."}

@app.post("/ask")
def ask_endpoint(query: Query):
    answer =ask(client, query.question)
    return { "answer" : answer, "sources": extract_sources(answer)}
