# Evaluating LLM Systems

Evaluation is how you know an LLM system actually works instead of just assuming it does. Unlike traditional software, LLM outputs are open-ended, so evaluation usually means defining test cases and scoring the responses against expectations.

Retrieval evaluation checks whether the right documents come back for a set of test questions. Each test case pairs a question with the source that should answer it, and you measure how often the correct source appears in the top results. This is the first thing to measure in a RAG system, because a wrong retrieval makes a correct answer impossible.

Answer evaluation checks whether the generated response is correct and grounded. This is harder to measure automatically. A common approach is LLM-as-judge, where a second model scores an answer against a reference or a rubric — for example, rating whether the answer is actually supported by the retrieved sources.

Adversarial test cases probe weak spots deliberately. For retrieval, paraphrased questions with no keyword overlap test whether the system understands meaning rather than matching words. Cases that are expected to fail are valuable because they reveal real limitations instead of hiding them.

Good evaluation is measured, not assumed. Reporting a concrete accuracy number, and being honest about what the test set does and does not cover, is what separates a system you can trust from one you merely hope works.
