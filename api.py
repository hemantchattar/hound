from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
import re
from hound_graph import app as agent_app

# Every /ask call spends real API credits (Anthropic + Voyage + Tavily), so the public
# endpoint is rate-limited. Limits live in memory: they reset on restart and are per-instance,
# which is fine for a single-instance demo (use a Redis storage_uri if scaled out).
PER_IP_LIMIT = "5/minute;30/day"
# X-Forwarded-For can be spoofed to dodge the per-IP limit, so a global cap across all
# clients is the real spend ceiling.
GLOBAL_LIMIT = "200/day"

limiter = Limiter(key_func=get_remote_address)

app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    session_id: str = Field(min_length=1, max_length=100)


def extract_sources(answer: str) -> list[str]:
    bracketed = re.findall(r"\[([^\]]+)\]", answer)
    urls = re.findall(r"https?://\S+", answer)
    return list(dict.fromkeys(bracketed + urls))


@app.get("/")
def read_root():
    return FileResponse("static/index.html")


@app.post("/ask")
@limiter.limit(GLOBAL_LIMIT, key_func=lambda request: "global")
@limiter.limit(PER_IP_LIMIT)
def ask_endpoint(request: Request, query: Query):  # slowapi needs the `request` argument
    config = {"configurable": {"thread_id": query.session_id}}
    result = agent_app.invoke({"messages": [("user", query.question)]}, config)
    answer = result["messages"][-1].content
    return {"answer": answer, "sources": extract_sources(answer)}
