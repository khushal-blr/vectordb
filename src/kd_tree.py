# Phase 2b — KD-Tree
# Recursive binary space partitioning.
# Cycles through dimensions for splits; prunes subtrees via ball-within-hyperslab check.
# Works well for d ≤ 20; degrades toward brute force at high d (curse of dimensionality).
