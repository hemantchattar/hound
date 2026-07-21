# Vector Databases

A vector database stores embeddings — numeric vectors that represent the meaning of text, images, or other data — and lets you search them by similarity. Given a query vector, it returns the stored vectors closest to it, which correspond to the most semantically similar items.

For a small collection you can hold the vectors in memory and compare the query against every one by brute force. This works but grows slow as the collection gets large. A vector database adds persistence, metadata filtering, and approximate-nearest-neighbor indexes that keep similarity search fast even across millions of vectors.

Similarity is usually measured with cosine similarity, which compares the direction of two vectors regardless of their magnitude, ranging from -1 to 1 where higher means more aligned in meaning. Some databases default to Euclidean (L2) distance instead, so the metric is often configurable when you create a collection.

Popular vector databases include Chroma, FAISS, pgvector, and Pinecone. Chroma is a lightweight local option good for prototyping; FAISS is a fast similarity-search library; pgvector adds vector search to PostgreSQL; and Pinecone is a hosted, managed service. They differ mainly in persistence, scale, and operational overhead.

A vector database is only one component of a retrieval system. You still need an embedding model to turn text into vectors, a chunking strategy to decide what gets embedded, and retrieval logic to assemble the results into a useful prompt for the model.
