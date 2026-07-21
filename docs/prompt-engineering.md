# Prompt Engineering

Prompt engineering is the practice of writing the input to a language model so it produces the output you want. Because the model's behavior is shaped entirely by its context, small changes in wording, structure, and examples can change the results significantly.

A system prompt sets the model's role, constraints, and behavior for the whole conversation. Clear instructions about tone, format, and what to do when unsure work better than vague ones. Being specific about the desired output — such as asking for JSON or a numbered list — improves reliability.

Few-shot prompting provides examples of the desired input-output behavior directly in the prompt. Showing the model two or three correctly formatted examples often works better than describing the format in words alone.

Grounding instructions tell the model to answer only from the provided context and to say it does not know when the context does not contain the answer. This is central to reducing hallucination in retrieval systems.

Modern models follow instructions more literally than older ones, so overly forceful phrasing like "you MUST always" can make a model overuse a tool or behavior. Clear, plain instructions usually work better than aggressive ones.
