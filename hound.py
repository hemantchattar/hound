import os
import sys

import anthropic

from dotenv import load_dotenv
load_dotenv()

MODEL = "claude-opus-4-8"

def calculator(a: float, b:float, operator: str) -> str:
    if operator == "add":
        result = a + b
    elif operator == "subtract":
        result = a - b
    elif operator == "multiply":
        result = a * b
    elif operator == "divide":
        result = a / b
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

def build_client() -> anthropic.Anthropic:
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("ERROR: set ANTHROPIC_API_KEY first ")
    return anthropic.Anthropic()

def ask(client:anthropic.Anthropic, question:str)->str:
    messages=[{"role": "user", "content": question}]

    for _turn in range(10):
        response = client.messages.create(
            model = MODEL,
            max_tokens = 512,
            messages = messages,
            tools = [CALCULATOR_TOOL]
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
                output = calculator(block.input["a"], block.input["b"], block.input["operator"])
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

