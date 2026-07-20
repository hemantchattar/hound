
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