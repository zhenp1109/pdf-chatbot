from embed_store import search, client

SYSTEM_PROMPT = """You are a helpful assistant answering questions about a specific document.
Only use the provided context to answer. If the answer isn't in the context,
say "I couldn't find that in the document" rather than guessing.
Always cite the page number(s) you used, like (p. 4)."""

def ask(question: str, k: int = 5) -> dict:
    retrieved = search(question, k=k)
    context = "\n\n".join(
        f"[Page {r['page']}]\n{r['text']}" for r in retrieved
    )

    user_prompt = f"""Context from the document:
{context}

Question: {question}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    return {
        "answer": response.choices[0].message.content,
        "sources": sorted(set(r["page"] for r in retrieved)),
    }

if __name__ == "__main__":
    result = ask("What is the annual base salary?")
    print(result["answer"])
    print("Sources: pages", result["sources"])
