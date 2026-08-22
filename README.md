# my-rag — chat local con tus documentos

IA que responde **solo** con lo que hay en tus archivos. Corre en el PC, sin APIs de pago y sin enviar datos a la nube.

Proyecto personal para entender RAG de punta a punta: ingesta, embeddings, búsqueda vectorial y generación.

---

## El problema

Un LLM genérico no conoce tus notas, CVs o docs internos. Si le pegas todo el texto en el prompt, se acaba el contexto y se mezcla ruido.

**RAG** (Retrieval-Augmented Generation) busca primero los trozos más relevantes y se los pasa al modelo como contexto. Así la respuesta va anclada a fuentes reales.

## Cómo funciona

```
data/*.txt  →  ingest.py  →  Chroma (vectores)
                                  ↓
pregunta  →  busca los 3 más parecidos  →  Ollama responde
```

1. **Ingesta** — lee `.txt` / `.md` de `data/` y los guarda como vectores en Chroma.
2. **Búsqueda** — la pregunta se convierte en vector y se recuperan los 3 documentos más similares.
3. **Respuesta** — Qwen 2.5 (3B) genera la respuesta **usando únicamente** ese contexto, con la fuente de cada fragmento.

El modelo no “ve” la carpeta: solo ve lo que el pipeline le inyecta.

## Stack

| Pieza | Rol |
|---|---|
| Python | orquestación |
| Ollama | LLM y embeddings en local (`qwen2.5:3b`, `nomic-embed-text`) |
| LangChain | conecta modelo, embeddings y vector store |
| Chroma | base vectorial persistente |

Sin OpenAI, sin claves, sin internet en tiempo de ejecución (salvo la instalación).

## Decisiones de diseño

- **Todo local** — privacidad y coste cero de inferencia.
- **Reindexado limpio** — `ingest.py` borra y regenera Chroma para no arrastrar documentos de pruebas.
- **Prompt cerrado** — el modelo debe responder con la info recuperada, no inventar.
- **Scripts separados** — ingesta, chat y búsqueda, para poder probar cada capa.

## Estructura

```
my-rag/
├── data/          documentos que la IA puede usar
├── ingest.py      indexa data/ en Chroma
├── chat.py        chat interactivo con RAG
├── query.py       inspección de retrieval (sin LLM)
└── FAQS.txt       notas de uso
```

`chroma_db/` se genera al indexar. No forma parte del código.

## Cómo probarlo (opcional)

Hace falta [Ollama](https://ollama.com) con `qwen2.5:3b` y `nomic-embed-text`.

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python ingest.py
python chat.py
```

---

Proyecto de laboratorio: un RAG mínimo, legible y funcional — no un producto en producción.
