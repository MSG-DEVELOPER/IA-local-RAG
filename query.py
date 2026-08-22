from langchain_ollama import OllamaEmbeddings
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

results = db.similarity_search(
    "¿Qué stack usa este proyecto?",
    k=3,
)

for i, doc in enumerate(results, 1):
    source = doc.metadata.get("source", "?")
    print(f"--- resultado {i} ({source}) ---")
    print(doc.page_content)
    print()
