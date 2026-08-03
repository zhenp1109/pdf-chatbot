import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
# Works locally (reads .env) AND on Streamlit Cloud (reads st.secrets)
api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Batch-embeds a list of strings, returns one vector per string."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts,
    )
    return [item.embedding for item in response.data]

import chromadb
from ingest import extract_text_by_page, chunk_pages

chroma_client = chromadb.PersistentClient(path="./chroma_db")

def build_index(pdf_path: str, collection_name: str = "pdf_docs"):
    # start fresh each time this PDF is (re)indexed
    try:
        chroma_client.delete_collection(collection_name)
    except Exception:
        pass
    collection = chroma_client.create_collection(collection_name)

    pages = extract_text_by_page(pdf_path)
    chunks = chunk_pages(pages)

    # batch embeddings 100 at a time to stay under API request limits
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        vectors = embed_texts([c["text"] for c in batch])
        collection.add(
            ids=[c["chunk_id"] for c in batch],
            embeddings=vectors,
            documents=[c["text"] for c in batch],
            metadatas=[{"page": c["page"]} for c in batch],
        )
    return collection

def search(query: str, collection_name: str = "pdf_docs", k: int = 5):
    collection = chroma_client.get_collection(collection_name)
    query_vector = embed_texts([query])[0]
    results = collection.query(query_embeddings=[query_vector], n_results=k)
    return [
        {"text": doc, "page": meta["page"]}
        for doc, meta in zip(results["documents"][0], results["metadatas"][0])
    ]

if __name__ == "__main__":
    build_index("sample.pdf")
    print(search("What is this document about?"))
