# LLM Agents and Tool Use

An agent is a language model placed inside a loop where it can call tools, observe the results, and decide what to do next. Instead of answering in a single step, the model can search, run code, or look something up, then use what it learned to take another action — repeating until it has enough information to respond.

Tool use, also called function calling, is the mechanism behind agents. The developer describes each tool with a name, a description, and a schema for its inputs. When the model decides a tool is needed, it returns a structured request naming the tool and its arguments. The application runs the tool and feeds the result back, and the model continues.

The core of an agent is the loop: send the conversation to the model, check whether it requested a tool, run the tool if so, append the result to the conversation, and repeat until the model produces a final answer. A step cap is usually added so the loop cannot run forever.

Memory in a simple agent is just the growing message history — each tool call and its result is appended, so the model always has the full context of what it has already tried. More advanced agents add external memory that persists across sessions.

Good tool design matters. A tool's description should say not only what it does but when to call it, because the model relies on that description to decide. Tools with side effects, such as sending email or deleting data, are often gated behind human approval.
