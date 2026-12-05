"""Local retrieval adapter. Uses Sentence Transformers + FAISS when installed and enabled;
lexical cosine-free overlap fallback keeps the demo fully offline and dependency-light."""
import os, re
class PolicyRetriever:
    def __init__(self, clauses):
        self.clauses = clauses
        self.index = None
        if os.getenv("VOICEGUARD_EMBEDDINGS", "0") == "1":
            from sentence_transformers import SentenceTransformer
            import faiss, numpy as np
            self.model = SentenceTransformer(os.getenv("VOICEGUARD_EMBED_MODEL", "all-MiniLM-L6-v2"))
            vectors = self.model.encode(clauses, normalize_embeddings=True).astype("float32")
            self.index = faiss.IndexFlatIP(vectors.shape[1]); self.index.add(vectors)
    def retrieve(self, query, k=3):
        if self.index is not None:
            import numpy as np
            q = self.model.encode([query], normalize_embeddings=True).astype("float32")
            _, ids = self.index.search(q, min(k, len(self.clauses)))
            return [self.clauses[i] for i in ids[0] if i >= 0]
        words = set(re.findall(r"\w+", query.lower()))
        return sorted(self.clauses, key=lambda c: len(words & set(re.findall(r"\w+", c.lower()))), reverse=True)[:k]
