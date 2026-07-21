# Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation is a technique for grounding a language model's answers in external documents instead of relying only on what the model memorized during training. At query time, the system retrieves the most relevant passages from a document collection and puts them in the prompt, so the model answers from that supplied context rather than its own memory.

RAG has two phases. Ingestion happens once: documents are loaded, split into smaller chunks, embedded into vectors, and stored. Query time happens per question: the question is embedded the same way, the most similar chunks are retrieved, and those chunks are added to the prompt before the model generates an answer.

The main benefit of RAG is grounding. Because answers are drawn from real source material, the model is far less likely to hallucinate, and it can answer questions about private or recent data that was never part of its training set. Updating the knowledge base is as simple as changing the documents — no retraining required.

Chunking is a key design choice. Splitting documents into passages lets retrieval return the specific relevant section rather than a whole file. Chunks that are too large dilute the embedding and blur meaning; chunks that are too small lose context. A common approach is fixed-size chunks with some overlap so information at boundaries is not lost.

A frequent failure mode is retrieval returning irrelevant chunks, which leads the model to answer from poor context. Measuring retrieval quality — did the correct source come back in the top results — is the first thing to evaluate, because if retrieval is wrong, the final answer cannot be right.
