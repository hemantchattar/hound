from fastapi import FastAPI
from pydantic import BaseModel
from hound import build_client, ask
import re
from fastapi.responses import FileResponse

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
    return FileResponse("static/index.html")

@app.post("/ask")
def ask_endpoint(query: Query):
    answer =ask(client, query.question)
    return { "answer" : answer, "sources": extract_sources(answer)}
