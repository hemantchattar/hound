import os
from pathlib import Path
from collections.abc import Iterator
import voyageai
from dotenv import load_dotenv
load_dotenv()

vo = voyageai.Client()
EMBEDDING_MODEL = "voyage-4-large"
import chromadb
from chromadb import Collection
chroma_client = chromadb.Client()

collection = chroma_client.get_or_create_collection(name="hound",
                                                 metadata={"hnsw:space": "cosine"}
                                                 )

from tavily import TavilyClient
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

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
        documents, model=EMBEDDING_MODEL, input_type="document"
    ).embeddings

def build_index(docs_dir: str="docs") -> Collection:
    ids, docs, metas = [], [], []
    
    for filename, text in load_documents(docs_dir): #load documents returns a list of (filename, text)
        for i, piece in enumerate(chunk_text(text)):
            ids.append(f"{filename}#{i}")
            docs.append(piece)
            metas.append({"source": filename})
    
    if not docs:
        return collection
            
    embeddings = documents_embeddings(docs)
    collection.upsert(
        ids=ids,
        documents=docs,
        metadatas=metas,
        embeddings=embeddings
    )

    return collection

def query_embedding(query: str):
    return vo.embed(
        [query], model=EMBEDDING_MODEL, input_type="query"
    ).embeddings

