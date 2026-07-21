# Embeddings

An embedding is a list of numbers (a vector) that captures the *meaning* of a piece of
text. Texts with similar meaning get vectors that are close together in space, even if
they use different words. "How do I reset my password?" and "I forgot my login" land near
each other.

Embeddings are what make semantic search possible. Instead of matching keywords, you
embed the query and every document, then find the documents whose vectors are closest to
the query's vector.

Closeness is usually measured with cosine similarity — the cosine of the angle between two
vectors. It ranges from -1 (opposite) to 1 (identical direction); higher means more
similar. It ignores vector length and only cares about direction, which is what you want
for comparing meaning.

Embedding models like all-MiniLM-L6-v2 are small and fast enough to run locally on a CPU,
producing a fixed-size vector (384 numbers for that model) for any input text.
