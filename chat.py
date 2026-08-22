from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434",
)

db = Chroma(
    collection_name="docs",
    embedding_function=embeddings,
    persist_directory="./chroma_db",
)

llm = OllamaLLM(
    model="qwen2.5:3b",
    base_url="http://127.0.0.1:11434",
)

print("Chat RAG listo. Escribe 'salir' para terminar.\n")

while True:
    question = input("Tu: ").strip()
    if not question:
        continue
    if question.lower() in {"salir", "exit", "quit"}:
        break

    docs = db.similarity_search(question, k=3)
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

    response = llm.invoke(prompt)
    print(f"IA: {response}\n")
