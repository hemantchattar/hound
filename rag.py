from pathlib import Path
from collections.abc import Iterator
import voyageai

vo = voyageai.Client()

#load documents -> chunking -> embedding
def load_documents(docs_dir: str)-> list[tuple[str, str]]:
    documents = []
    for path in sorted(Path(docs_dir).glob("*.md")):
        documents.append((path.name, path.read_text()))
    return documents

def chunk_text(text: str)-> Iterator[str]:
    for piece in text.split("\n\n"):
        piece = piece.strip()
        if piece:
            yield piece

def documents_embeddings(documents: list[str]):
    return vo.embed(
        documents, model="voyage-4-large", input_type="document"
    ).embeddings

