# VectorDB — Python Build Plan

> Port of the C++ VectorDB project. Built phase by phase for deep understanding.

---

## Phases

### Phase 1 — Distance Metrics (`src/distance.py`)
Implement from scratch using only numpy:
- `cosine_similarity(a, b)` — dot(a,b) / (‖a‖·‖b‖)
- `euclidean_distance(a, b)` — √Σ(aᵢ−bᵢ)²
- `manhattan_distance(a, b)` — Σ|aᵢ−bᵢ|

Write tests in `tests/test_distance.py`. Verify against known values.

**Why first:** Every search algorithm depends on these. Getting them right and understood is the foundation.

---

### Phase 2a — Brute Force (`src/brute_force.py`)
- `insert(id, vector)` — store vector
- `search(query, k, metric)` → list of (id, distance) sorted ascending
- O(N·d) — scan every vector, compute distance, return top-k via heapq

Write tests in `tests/test_brute_force.py`.

**Why:** This is the ground truth. Every faster algorithm is validated against it.

---

### Phase 2b — KD-Tree (`src/kd_tree.py`)
- Recursive binary tree, splits on median of widest dimension
- `search` prunes subtrees using ball-within-hyperslab check
- O(log N) for low dims, degrades to O(N) at high dims

Write tests in `tests/test_kd_tree.py`. Results must match brute force for d=16.

**Why:** Classic spatial index. Forces you to understand the curse of dimensionality by seeing it fail at 768D.

---

### Phase 2c — HNSW (`src/hnsw.py`)
Key concepts to implement:
- Random layer assignment: `floor(-ln(uniform(0,1)) * mL)` where `mL = 1/ln(M)`
- Insert: greedy search top→bottom, beam search at each layer, bidirectional edge connects
- Search: greedy descent to layer 0, beam search with priority queue (size=ef)
- Params: `M=16`, `ef_construction=200`, `ef=50`

Write tests in `tests/test_hnsw.py`. Measure recall@5 vs brute force (target ≥ 0.95).

**Why:** The algorithm that powers Pinecone, Weaviate, Chroma. Most important to understand deeply.

---

### Phase 3 — Unified VectorDB + Demo Vectors (`src/vector_db.py`, `demo/demo_vectors.py`)
- `VectorDB` class wraps all 3 indexes, keeps them in sync on insert/delete
- `search(query, algo, metric, k)` dispatches to the right index
- `benchmark(query, metric, k)` runs all 3, returns results + timing
- Load 20 pre-defined 16D demo vectors (CS, Math, Food, Sports categories)

---

### Phase 4 — REST API (`api/routes.py`, `main.py`)
FastAPI app with all endpoints from the original C++ version:
- `GET /search`, `POST /insert`, `DELETE /delete/{id}`, `GET /items`
- `GET /benchmark`, `GET /hnsw-info`, `GET /stats`

Run with: `uvicorn main:app --reload`

---

### Phase 5 — Embeddings + RAG (`src/ollama_client.py`, `src/document_db.py`)
- `OllamaClient`: async httpx calls to `/api/embeddings` and `/api/generate`
- `DocumentDB`: HNSW index for 768D vectors, text chunking (250 words, 50-word overlap)
- RAG pipeline: embed question → HNSW search → inject chunks as context → stream LLM answer
- Add document endpoints: `POST /doc/insert`, `GET /doc/list`, `POST /doc/ask`

Requires Ollama running locally with `nomic-embed-text` and `llama3.2` pulled.

---

### Phase 6 — Web UI (`frontend/index.html`)
Single-file HTML/JS frontend:
- Tab 1: Search demo vectors, algorithm picker, metric picker, scatter plot (PCA → 2D)
- Tab 2: Embed + insert real documents
- Tab 3: RAG chat with streaming typewriter effect, context chips

Served by FastAPI `StaticFiles` mount.

---

## Running the Project (final state)

```bash
# Install deps
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Start Ollama (needs nomic-embed-text + llama3.2 pulled)
ollama serve

# Start server
python main.py
# → http://localhost:8000
```

---

## File Map

```
vectordb/
├── src/
│   ├── distance.py       Phase 1 — 3 distance metrics
│   ├── brute_force.py    Phase 2a — O(N·d) exact search
│   ├── kd_tree.py        Phase 2b — O(log N) exact, low-dim
│   ├── hnsw.py           Phase 2c — O(log N) approx, any dim
│   ├── vector_db.py      Phase 3 — unified interface
│   ├── document_db.py    Phase 5a — doc chunking + 768D HNSW
│   └── ollama_client.py  Phase 5b — Ollama HTTP client
├── api/
│   └── routes.py         Phase 4 — FastAPI endpoints
├── frontend/
│   └── index.html        Phase 6 — Web UI
├── demo/
│   └── demo_vectors.py   Phase 3 — 20 pre-loaded 16D vectors
├── tests/
│   ├── test_distance.py
│   ├── test_brute_force.py
│   ├── test_kd_tree.py
│   └── test_hnsw.py
├── main.py               Phase 4 — uvicorn entry point
├── requirements.txt
└── PLAN.md               ← this file
```
