import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

load_dotenv()

DATA_DIR = Path("data")
EXTENSIONS = {".txt", ".md", ".pdf"}
COLLECTION_NAME = "docs"
# nomic-embed-text → 768 dims
VECTOR_SIZE = 768

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if not QDRANT_URL or not QDRANT_API_KEY:
    raise SystemExit("Faltan QDRANT_URL o QDRANT_API_KEY en el entorno / .env")


def read_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    raise ValueError(f"Extension no soportada: {suffix}")


embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434",
)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)

files = sorted(
    p for p in DATA_DIR.rglob("*")
    if p.is_file() and p.suffix.lower() in EXTENSIONS
)

if not files:
    raise SystemExit(f"No hay archivos {EXTENSIONS} en {DATA_DIR}/")

documents: list[Document] = []
for path in files:
    text = read_file(path).strip()
    if not text:
        print(f"SKIP (vacio): {path}")
        continue
    chunks = splitter.create_documents(
        texts=[text],
        metadatas=[{"source": str(path)}],
    )
    documents.extend(chunks)

if not documents:
    raise SystemExit("No hay texto extraible para indexar")

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

if client.collection_exists(COLLECTION_NAME):
    client.delete_collection(COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
)

db = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings,
)

db.add_documents(documents)

print(f"OK: {len(files)} archivo(s) -> {len(documents)} chunk(s) en Qdrant/{COLLECTION_NAME}")
for path in files:
    print(f"  - {path}")
