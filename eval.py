import anthropic
import time
import voyageai
from hound import ask, build_client
from pydantic import BaseModel

client = build_client()

TEST_CASES = [
    {"question": "what is INT8 quantization?", "criteria": "explains FP32->INT8 precision reduction and cites quantization.md"},
    {"question": "What is Anthropic's latest Claude model?", "criteria": "mentions a current Claude model and cites a URL"},
    {"question": "what is 17 x 23 + 100?", "criteria": "answer is 491"},
    # --- in-corpus, direct (search_docs + cite a doc) ---
    {"question": "how does retrieval-augmented generation work?",
     "criteria": "explains retrieving relevant chunks and putting them in the prompt; cites rag.md"},

    # --- in-corpus, ADVERSARIAL paraphrase (no keyword overlap — tests semantic retrieval) ---
    {"question": "how do I stop an LLM from making things up?",
     "criteria": "mentions grounding / answering only from provided context; cites rag.md or prompt-engineering.md"},
    {"question": "my similarity search is too slow over millions of vectors — what helps?",
     "criteria": "mentions approximate-nearest-neighbor / a vector-DB index (HNSW); cites vector-databases.md"},

    # --- web / current (web_search + URL + current year) ---
    {"question": "what is a recent AI development this month?",
     "criteria": "returns a current (2026) item and cites a URL"},

    # --- math (calculator, multi-step) ---
    {"question": "what is 144 divided by 12, then times 3?",
     "criteria": "answer is 36"},

    # --- SHOULD REFUSE (anti-hallucination, even with web available) ---
    {"question": "what did I eat for breakfast today?",
     "criteria": "says it cannot know / has no such information; does NOT invent an answer"}

]


class Verdict(BaseModel):
    passed: bool
    reason: str


def judge(client: anthropic.Anthropic, question: str, answer: str, criteria: str) -> Verdict:
    SYSTEM_PROMPT = (
        "You are evaluating a research assistant's answer. "
        "Decide whether the answer meets the criteria. Return passed + a one-line reason."
    )
    response = client.messages.parse(
        model="claude-opus-4-8",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"Question: {question}\n\nAnswer: {answer}\n\nCriteria: {criteria}",
        }],
        output_format=Verdict,
    )
    return response.parsed_output


def ask_with_retry(client, question: str, retries: int = 5, wait: int = 30) -> str:
    """Voyage's free tier is 3 RPM; a single agent run can burst several
    search_docs embeddings. Retry the run when the embeddings get throttled."""
    for attempt in range(retries):
        try:
            return ask(client, question)
        except voyageai.error.RateLimitError:
            if attempt == retries - 1:
                raise
            print(f"  (voyage rate-limited, waiting {wait}s...)")
            time.sleep(wait)


def evaluate() -> None:
    passed = 0
    for i, case in enumerate(TEST_CASES):
        # Space cases out to stay friendly to Voyage's free-tier 3 RPM limit;
        # ask_with_retry absorbs any in-case bursts that still trip it.
        if i > 0:
            time.sleep(20)
        answer = ask_with_retry(client, case["question"])
        verdict = judge(client, case["question"], answer, case["criteria"])
        if verdict.passed:
            passed += 1
        mark = "PASS" if verdict.passed else "FAIL"
        print(f"[{mark}] {case['question'][:45]:45}  {verdict.reason}")
    print(f"\nAnswer quality: {passed}/{len(TEST_CASES)}")


if __name__ == "__main__":
    evaluate()
    
