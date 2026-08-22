import shutil
from pathlib import Path

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

DATA_DIR = Path("data")
PERSIST_DIR = Path("./chroma_db")
EXTENSIONS = {".txt", ".md"}

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434",
)

files = sorted(
    p for p in DATA_DIR.rglob("*")
    if p.is_file() and p.suffix.lower() in EXTENSIONS
)

if not files:
    raise SystemExit(f"No hay archivos {EXTENSIONS} en {DATA_DIR}/")

documents = [
    Document(
        page_content=path.read_text(encoding="utf-8"),
        metadata={"source": str(path)},
    )
    for path in files
]

# Reindex limpio: no arrastra documentos antiguos
if PERSIST_DIR.exists():
    shutil.rmtree(PERSIST_DIR)

db = Chroma(
    collection_name="docs",
    embedding_function=embeddings,
    persist_directory=str(PERSIST_DIR),
)

db.add_documents(documents)

print(f"OK: {len(documents)} archivo(s) indexados desde {DATA_DIR}/")
for path in files:
    print(f"  - {path}")
