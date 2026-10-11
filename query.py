import os

from dotenv import load_dotenv
from langchain_ollama import OllamaEmbeddings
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

question = input("Pregunta: ").strip()
if not question:
    raise SystemExit("Pregunta vacia")

results = db.similarity_search(question, k=3)

for i, doc in enumerate(results, 1):
    source = doc.metadata.get("source", "?")
    print(f"--- resultado {i} ({source}) ---")
    print(doc.page_content)
    print()
