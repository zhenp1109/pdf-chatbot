import re
from pypdf import PdfReader

def extract_text_by_page(pdf_path: str) -> list[dict]:
    """Returns a list like [{'page': 1, 'text': '...'}, ...]"""
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages):
        raw = page.extract_text() or ""
        cleaned = clean_text(raw)
        if cleaned.strip():
            pages.append({"page": i + 1, "text": cleaned})
    return pages

def clean_text(text: str) -> str:
    # collapse repeated whitespace/newlines left behind by pdf extraction
    text = re.sub(r"\s+", " ", text)
    # drop stray page-number-only artifacts like "12" or "Page 12"
    text = re.sub(r"\bPage\s*\d+\b", "", text, flags=re.IGNORECASE)
    return text.strip()

if __name__ == "__main__":
    pages = extract_text_by_page("sample.pdf")
    print(f"Extracted {len(pages)} pages")
    print(pages[0]["text"][:300])

import tiktoken

encoder = tiktoken.get_encoding("cl100k_base")

def chunk_pages(pages: list[dict], chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """
    Splits each page's text into token-bounded chunks with overlap.
    Returns [{'text': ..., 'page': ..., 'chunk_id': ...}, ...]
    """
    chunks = []
    chunk_id = 0
    for page in pages:
        tokens = encoder.encode(page["text"])
        start = 0
        while start < len(tokens):
            end = min(start + chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text = encoder.decode(chunk_tokens)
            chunks.append({
                "chunk_id": f"chunk_{chunk_id}",
                "page": page["page"],
                "text": chunk_text,
            })
            chunk_id += 1
            if end == len(tokens):
                break
            start = end - overlap  # step forward, keeping overlap tokens
    return chunks

if __name__ == "__main__":
    pages = extract_text_by_page("sample.pdf")
    chunks = chunk_pages(pages)
    print(f"Created {len(chunks)} chunks from {len(pages)} pages")
    print(chunks[0])
