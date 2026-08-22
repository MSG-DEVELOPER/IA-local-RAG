<div align="center">

# my-rag

### Chat local con tus documentos · RAG · sin nube

IA que responde **solo** con lo que hay en tus archivos.
Corre en el PC: sin APIs de pago y sin enviar datos fuera.

<br/>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-Orchestration-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=for-the-badge&logo=ollama&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-FC4C02?style=for-the-badge)
![Qwen](https://img.shields.io/badge/Qwen_2.5-3B-613FE5?style=for-the-badge)
![RAG](https://img.shields.io/badge/Architecture-RAG-6C63FF?style=for-the-badge)

<br/>

![Local](https://img.shields.io/badge/Inferencia-100%25%20local-2ea44f?style=flat-square)
![APIs](https://img.shields.io/badge/APIs-ninguna-lightgrey?style=flat-square)
![Status](https://img.shields.io/badge/Estado-lab%20%2F%20portfolio-informational?style=flat-square)

</div>

---

## Tabla de contenidos

- [Qué es](#-qué-es)
- [Cómo funciona](#-cómo-funciona)
- [Stack](#-stack)
- [Decisiones de diseño](#-decisiones-de-diseño)
- [Estructura](#-estructura)
- [Cómo probarlo](#-cómo-probarlo)

---

## Qué es

Un LLM genérico no conoce tus notas ni docs internos.
Si le pegas todo el texto en el prompt, se acaba el contexto y se mezcla ruido.

**RAG** (*Retrieval-Augmented Generation*) busca primero los trozos más relevantes
y se los pasa al modelo como contexto. La respuesta queda anclada a fuentes reales.

Este repo es un laboratorio de punta a punta: ingesta → embeddings → búsqueda vectorial → generación.

| | |
|---|---|
| **Problema** | El modelo no “ve” tus archivos |
| **Enfoque** | Recuperar 3 documentos similares y generar con ese contexto |
| **Constraint** | Todo local (Ollama). Cero claves. Cero cloud |

---

## Cómo funciona

```mermaid
flowchart LR
  A["data/*.txt"] --> B["ingest.py"]
  B --> C[("Chroma")]
  D["Pregunta"] --> E["chat.py"]
  C --> E
  E --> F["Ollama · Qwen 2.5"]
  F --> G["Respuesta + fuente"]
```

1. **Ingesta** — lee `.txt` / `.md` de `data/` y los guarda como vectores en Chroma.
2. **Búsqueda** — la pregunta se convierte en vector; se recuperan los 3 más similares.
3. **Respuesta** — Qwen 2.5 (3B) genera **usando únicamente** ese contexto, citando la fuente.

El modelo no ve la carpeta. Solo ve lo que el pipeline le inyecta.

---

## Stack

| Badge | Pieza | Rol |
|---|---|---|
| ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) | Python | Orquestación del pipeline |
| ![LangChain](https://img.shields.io/badge/LangChain-1.x-1C3C3C?logo=langchain&logoColor=white) | LangChain | LLM, embeddings y vector store |
| ![Ollama](https://img.shields.io/badge/Ollama-local-000000?logo=ollama&logoColor=white) | Ollama | Inferencia local |
| ![Chroma](https://img.shields.io/badge/ChromaDB-persistente-FC4C02) | Chroma | Base vectorial |
| ![Qwen](https://img.shields.io/badge/Qwen-2.5%203B-613FE5) | Qwen 2.5 3B | Generación de texto |
| ![nomic](https://img.shields.io/badge/nomic--embed--text-embeddings-0B7285) | nomic-embed-text | Embeddings |

Sin OpenAI. Sin internet en tiempo de ejecución (salvo la instalación).

---

## Decisiones de diseño

- **Todo local** — privacidad y coste cero de inferencia.
- **Reindexado limpio** — `ingest.py` borra y regenera Chroma; no arrastra docs viejos.
- **Prompt cerrado** — el modelo responde con la info recuperada, no inventa.
- **Scripts separados** — ingesta, chat y retrieval, para probar cada capa.

---

## Estructura

```text
my-rag/
├── data/           documentos que la IA puede usar
├── ingest.py       indexa data/ en Chroma
├── chat.py         chat interactivo con RAG
├── query.py        inspección de retrieval (sin LLM)
├── FAQS.txt        notas de uso
├── requirements.txt
└── README.md
```

`chroma_db/` se genera al indexar. No forma parte del código.

---

## Cómo probarlo

> Opcional. Hace falta [Ollama](https://ollama.com) con `qwen2.5:3b` y `nomic-embed-text`.

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python ingest.py
python chat.py
```

---

<div align="center">

**Lab de portafolio** · RAG mínimo, legible y funcional · no es un producto en producción

</div>
