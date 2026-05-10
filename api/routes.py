# Phase 4 — FastAPI Routes
# REST endpoints matching the C++ original:
#   GET  /search        — k-NN search (algo, metric, k)
#   POST /insert        — insert demo vector
#   DELETE /delete/{id} — delete by id
#   GET  /items         — list all vectors
#   GET  /benchmark     — run all 3 algos, return timing comparison
#   GET  /hnsw-info     — HNSW graph structure and layer stats
#   GET  /stats         — db statistics
#   POST /doc/insert    — embed + store document chunk
#   GET  /doc/list      — list document chunks
#   DELETE /doc/delete/{id}
#   POST /doc/ask       — RAG: retrieve + generate
#   GET  /status        — Ollama status
