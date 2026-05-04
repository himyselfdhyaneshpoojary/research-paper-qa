from langchain_ollama import OllamaLLM
from config import LLM_MODEL, TEMPERATURE


def build_prompt(question: str, chunks: list[dict]) -> str:
    context_parts = []
    for i, chunk in enumerate(chunks, start=1):
        context_parts.append(f"[{i}] Source: {chunk['source']}, Page: {chunk['page']}\n{chunk['text']}")
    context = "\n\n".join(context_parts)

    return f"""You are a research assistant. Answer the question using ONLY the context below.
Always cite your sources with the paper name and page number.
If the answer is not in the context, say: 'I could not find this in the ingested papers.'

Context:
{context}

Question: {question}

Answer:"""


def ask_llm(prompt: str) -> str:
    try:
        llm = OllamaLLM(model=LLM_MODEL, temperature=TEMPERATURE)
        return llm.invoke(prompt)
    except Exception as e:
        if "connection" in str(e).lower():
            raise RuntimeError("Ollama is not running. Start it with: ollama serve")
        if "model" in str(e).lower():
            raise RuntimeError(f"Model not found. Pull it with: ollama pull {LLM_MODEL}")
        raise


def format_and_print(answer: str, chunks: list[dict]):
    print("\n" + answer.strip())
    print("\nSources:")
    seen = set()
    for i, chunk in enumerate(chunks, start=1):
        key = (chunk["source"], chunk["page"])
        if key not in seen:
            print(f"  [{i}] {chunk['source']} — page {chunk['page']}")
            seen.add(key)
