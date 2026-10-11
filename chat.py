import os

from dotenv import load_dotenv
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if not QDRANT_URL or not QDRANT_API_KEY:
    raise SystemExit("Faltan QDRANT_URL o QDRANT_API_KEY en el entorno / .env")

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434",
)

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

db = QdrantVectorStore(
    client=client,
    collection_name="docs",
    embedding=embeddings,
)

llm = OllamaLLM(
    model="qwen2.5:3b",
    base_url="http://127.0.0.1:11434",
)


def answer(question: str) -> str:
    docs = db.similarity_search(question, k=2)
    context = "\n\n".join(
        f"[Fuente: {d.metadata.get('source', '?')}]\n{d.page_content}"
        for d in docs
    )

    prompt = f"""
Responde usando únicamente esta información:

{context}

Pregunta:
{question}
"""

    return llm.invoke(prompt)


if __name__ == "__main__":
    print("Chat RAG listo. Escribe 'salir' para terminar.\n")

    while True:
        question = input("Tu: ").strip()
        if not question:
            continue
        if question.lower() in {"salir", "exit", "quit"}:
            break

        print(f"IA: {answer(question)}\n")
