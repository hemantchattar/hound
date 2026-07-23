import os
import sys

import anthropic

from dotenv import load_dotenv
load_dotenv()

from datetime import date
from tools import calculator, CALCULATOR_TOOL, search_docs, SEARCH_TOOL, web_search, WEB_SEARCH_TOOL

MODEL = "claude-opus-4-8"


def build_client() -> anthropic.Anthropic:
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("ERROR: set ANTHROPIC_API_KEY first ")
    return anthropic.Anthropic()

def ask(client:anthropic.Anthropic, question:str)->str:
    messages=[{"role": "user", "content": question}]
    
    SYSTEM_PROMPT = f"""You are a research assistant that answers questions using the available tools.

                    Use search_docs for questions about the local knowledge base (AI/ML engineering:
                    RAG, embeddings, quantization, agents, vector DBs). Use calculator for math.

                    Today's date is {date.today()}.

                    When answering about current or recent events, search using the current year — not an older one.
            
                    Answer using what the tools return. When you use search_docs, cite the source document(s) 
                    — the [filename] shown in each result. If nothing relevant comes back, use web_search 
                    to find information on the web. If you can't find an answer, say you don't know. 
                    Do not make up answers. If you use web_search, cite the source URL(s) shown in the results.
                    """

    for _turn in range(10):
        response = client.messages.create(
            model = MODEL,
            max_tokens = 4096,
            messages = messages,
            system = SYSTEM_PROMPT,
            tools = [CALCULATOR_TOOL, SEARCH_TOOL, WEB_SEARCH_TOOL]
        )
        # handle stop reasons
        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return "(no answer)"
        elif response.stop_reason == "max_tokens":
            return "(max tokens reached, no answer)"

        messages.append({"role": "assistant", "content": response.content})

        tool_result = []
        
        for block in response.content:
            if block.type == "tool_use":
                print(f"[Claude called {block.name} {block.input}]")
                if block.name == "calculator":
                    output = calculator(block.input["a"], block.input["b"], block.input["operator"])
                elif block.name == "search_docs":
                    output = search_docs(block.input["query"], block.input.get("top_k", 3))
                elif block.name == "web_search":
                    output = web_search(block.input["query"], block.input.get("max_results", 3))
                else:
                    output = f"unknown tool {block.name}"

                tool_result.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": output
                })
        messages.append({"role": "user", "content": tool_result})
    

    return "(gave up after 10 turns)"

def main()->None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python hound.py 'question to ask Claude'")
    client = build_client()

    question = " ".join(sys.argv[1:])

    try:
        answer = ask(client, question)
    except Exception as e:
        sys.exit(f"Error: {e}")

    print(f"Answer: {answer}")


if __name__ == "__main__":
    main()

