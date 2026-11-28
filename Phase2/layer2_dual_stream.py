"""
Phase 2 - Layer 2: Dual-Stream Retrieval & Feature Extraction Engine
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Implements:
1. Stream A: Latent Dirichlet Allocation (LDA k=10) Topic Routing & 
             Long-Context Tokenization (up to 8,192 tokens for stack traces)
2. Stream B: Hybrid Retrieval Radar combining Dense Vector Search (Meta FAISS) 
             and Lexical Search (BM25) fused via Reciprocal Rank Fusion (RRF)
"""

import os
import re
import pickle
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional

# NLP & ML Libraries
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

# Topic Label Mapping for the 10 Eclipse Subsystems
TOPIC_NAMES = {
    0: "Editor & Text Modeling (editor, text, line, file, viewer, document)",
    1: "Debugger & Thread Runtime (debug, thread, breakpoint, launch, variable)",
    2: "Compiler & JDT Infrastructure (compiler, jdt, type, method, class, code)",
    3: "Workspace & Project Builders (workspace, project, resource, build, folder)",
    4: "UI & Presentation Views (ui, view, dialog, window, preference, wizard)",
    5: "PDE & Plugin Manifests (pde, plugin, manifest, feature, bundle)",
    6: "Team & Version Control (team, cvs, repository, synchronize, compare, branch)",
    7: "Search & AST Pattern Matching (search, match, element, pattern, query, scope)",
    8: "Documentation & Cheat Sheets (help, documentation, topic, content, cheat sheet)",
    9: "Platform Core & Runtime Monolith (platform, core, runtime, general, system)"
}


import joblib

class StreamATopicRouter:
    """Stream A: Subsystem Topic Modeling and Long-Context Analysis."""
    
    def __init__(self, lda_model_path: str, vectorizer_path: str):
        self.lda_model_path = lda_model_path
        self.vectorizer_path = vectorizer_path
        self.lda_model = None
        self.vectorizer = None
        self._load_models()

    def _load_models(self):
        if not os.path.exists(self.lda_model_path):
            raise FileNotFoundError(f"LDA model not found at {self.lda_model_path}")
        if not os.path.exists(self.vectorizer_path):
            raise FileNotFoundError(f"Vectorizer not found at {self.vectorizer_path}")
            
        try:
            self.lda_model = joblib.load(self.lda_model_path)
        except Exception:
            with open(self.lda_model_path, "rb") as f:
                self.lda_model = pickle.load(f)
                
        try:
            self.vectorizer = joblib.load(self.vectorizer_path)
        except Exception:
            with open(self.vectorizer_path, "rb") as f:
                self.vectorizer = pickle.load(f)

    def route_topic(self, cleaned_text: str) -> Dict[str, Any]:
        """Calculates 10-topic posterior distribution and assigns primary topic."""
        bow_vector = self.vectorizer.transform([cleaned_text])
        topic_distribution = self.lda_model.transform(bow_vector)[0]
        primary_topic_id = int(np.argmax(topic_distribution))
        confidence = float(topic_distribution[primary_topic_id])
        
        return {
            "topic_id": primary_topic_id,
            "topic_name": TOPIC_NAMES.get(primary_topic_id, f"Topic {primary_topic_id}"),
            "confidence": round(confidence, 4),
            "distribution": [round(float(p), 4) for p in topic_distribution]
        }

    def analyze_context_length(self, raw_text: str) -> Dict[str, Any]:
        """Analyzes token sequence length and stack trace preservation."""
        tokens = raw_text.split()
        token_count = len(tokens)
        
        # Check against legacy 512-token truncation
        truncated_in_bert_base = token_count > 512
        stack_trace_detected = bool(re.search(r"(\sat\s[a-zA-Z0-9_$.]+\([a-zA-Z0-9_$.]+:\d+\)|Exception|Error:)", raw_text))
        
        return {
            "word_count": token_count,
            "estimated_token_count": int(token_count * 1.3),
            "stack_trace_detected": stack_trace_detected,
            "truncated_by_standard_bert_512": truncated_in_bert_base,
            "supported_by_modernbert_8k": token_count <= 8192,
            "context_utilization_8k_pct": round((token_count / 8192) * 100, 2)
        }


class StreamBHybridRadar:
    """Stream B: Meta FAISS Dense Store + BM25 Lexical Hybrid Duplicate Radar."""
    
    def __init__(self, embedding_model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = embedding_model_name
        self.encoder = SentenceTransformer(embedding_model_name)
        self.faiss_index = None
        self.bm25_index = None
        self.metadata = []  # List of dicts: {issue_id, title, priority, component}
        self.corpus_tokens = []

    def build_index(self, corpus_df: pd.DataFrame, text_column: str = "Combined_Text", batch_size: int = 256):
        """Builds both FAISS Dense Index and BM25 Lexical Index from corpus."""
        print(f"Building Hybrid Retrieval Radar over {len(corpus_df):,} bug reports...")
        
        # 1. Prepare Metadata
        self.metadata = corpus_df[["Issue_id", "Priority", "Title", "Component"]].to_dict(orient="records")
        
        # 2. Tokenize for BM25
        print("  - Building Sparse BM25 Lexical Index...")
        texts = corpus_df[text_column].astype(str).tolist()
        self.corpus_tokens = [t.lower().split() for t in texts]
        self.bm25_index = BM25Okapi(self.corpus_tokens)
        
        # 3. Dense Embeddings for Meta FAISS
        print(f"  - Generating 384-d dense embeddings with {self.model_name}...")
        embeddings = self.encoder.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            normalize_embeddings=True,  # Normalizing enables Inner Product (IP) == Cosine Similarity
            convert_to_numpy=True
        ).astype(np.float32)
        
        # 4. Construct FAISS Index (IndexFlatIP for exact cosine similarity)
        dimension = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dimension)
        self.faiss_index.add(embeddings)
        print(f"  - Meta FAISS Index complete: {self.faiss_index.ntotal:,} vectors indexed.")

    def save(self, index_dir: str):
        """Serializes indexes and metadata to disk."""
        os.makedirs(index_dir, exist_ok=True)
        faiss_path = os.path.join(index_dir, "faiss_index.bin")
        meta_path = os.path.join(index_dir, "radar_metadata.pkl")
        bm25_path = os.path.join(index_dir, "bm25_index.pkl")
        
        faiss.write_index(self.faiss_index, faiss_path)
        with open(meta_path, "wb") as f:
            pickle.dump(self.metadata, f)
        with open(bm25_path, "wb") as f:
            pickle.dump({"bm25": self.bm25_index, "tokens": self.corpus_tokens}, f)
            
        print(f"Hybrid Radar saved successfully to {index_dir}")

    def load(self, index_dir: str):
        """Loads indexes and metadata from disk."""
        faiss_path = os.path.join(index_dir, "faiss_index.bin")
        meta_path = os.path.join(index_dir, "radar_metadata.pkl")
        bm25_path = os.path.join(index_dir, "bm25_index.pkl")
        
        if not (os.path.exists(faiss_path) and os.path.exists(meta_path) and os.path.exists(bm25_path)):
            raise FileNotFoundError(f"Missing required index files in {index_dir}")
            
        self.faiss_index = faiss.read_index(faiss_path)
        with open(meta_path, "rb") as f:
            self.metadata = pickle.load(f)
        with open(bm25_path, "rb") as f:
            bm25_data = pickle.load(f)
            self.bm25_index = bm25_data["bm25"]
            self.corpus_tokens = bm25_data["tokens"]

    def search_duplicates(self, query_text: str, top_k: int = 3, rrf_k: int = 60) -> List[Dict[str, Any]]:
        """
        Executes Hybrid Search via Reciprocal Rank Fusion (RRF):
        RRF(d) = (1 / (rrf_k + rank_bm25)) + (1 / (rrf_k + rank_dense))
        """
        retrieve_pool_size = max(top_k * 5, 20)
        
        # A. Dense FAISS Search
        query_vector = self.encoder.encode([query_text], normalize_embeddings=True, convert_to_numpy=True).astype(np.float32)
        dense_scores, dense_indices = self.faiss_index.search(query_vector, retrieve_pool_size)
        
        dense_ranks = {}
        dense_sims = {}
        for rank, (idx, score) in enumerate(zip(dense_indices[0], dense_scores[0])):
            if idx != -1:
                dense_ranks[idx] = rank + 1
                # Convert cosine similarity (-1 to 1) to percentage (0 to 100%)
                dense_sims[idx] = round(float(max(0.0, score)) * 100, 2)

        # B. Sparse BM25 Search
        query_tokens = query_text.lower().split()
        bm25_scores = self.bm25_index.get_scores(query_tokens)
        top_bm25_indices = np.argsort(bm25_scores)[::-1][:retrieve_pool_size]
        
        bm25_ranks = {}
        for rank, idx in enumerate(top_bm25_indices):
            if bm25_scores[idx] > 0:
                bm25_ranks[idx] = rank + 1

        # C. Reciprocal Rank Fusion (RRF)
        all_candidate_indices = set(dense_ranks.keys()).union(set(bm25_ranks.keys()))
        rrf_scored_candidates = []
        
        for idx in all_candidate_indices:
            r_dense = dense_ranks.get(idx, 1000)
            r_bm25 = bm25_ranks.get(idx, 1000)
            
            # Reciprocal Rank Fusion formulation
            rrf_score = (1.0 / (rrf_k + r_dense)) + (1.0 / (rrf_k + r_bm25))
            
            # Semantic similarity percentage
            sim_pct = dense_sims.get(idx, 0.0)
            meta = self.metadata[idx]
            
            rrf_scored_candidates.append({
                "issue_id": meta["Issue_id"],
                "priority": meta["Priority"],
                "title": meta["Title"],
                "component": meta["Component"],
                "similarity_pct": sim_pct,
                "rrf_score": round(rrf_score, 6),
                "dense_rank": r_dense if r_dense != 1000 else None,
                "bm25_rank": r_bm25 if r_bm25 != 1000 else None
            })
            
        # Sort by RRF score descending
        rrf_scored_candidates.sort(key=lambda x: x["rrf_score"], reverse=True)
        return rrf_scored_candidates[:top_k]


class Layer2DualStreamEngine:
    """Master Interface unifying Stream A and Stream B for Layer 2."""
    
    def __init__(self, lda_path: str, vec_path: str, radar_index_dir: Optional[str] = None):
        print("Initializing Layer 2 Dual-Stream Engine...")
        self.stream_a = StreamATopicRouter(lda_path, vec_path)
        self.stream_b = StreamBHybridRadar()
        
        if radar_index_dir and os.path.exists(radar_index_dir):
            print(f"Loading pre-computed Stream B Hybrid Radar from {radar_index_dir}...")
            self.stream_b.load(radar_index_dir)

    def process(self, query_text: str, top_k_duplicates: int = 3) -> Dict[str, Any]:
        """Runs unified Layer 2 dual-stream processing on any incoming bug report."""
        # 1. Stream A Processing
        context_metrics = self.stream_a.analyze_context_length(query_text)
        topic_assignment = self.stream_a.route_topic(query_text)
        
        # 2. Stream B Processing
        duplicates = []
        if self.stream_b.faiss_index is not None:
            duplicates = self.stream_b.search_duplicates(query_text, top_k=top_k_duplicates)
            
        return {
            "stream_a": {
                "topic_assignment": topic_assignment,
                "context_window_metrics": context_metrics
            },
            "stream_b": {
                "duplicate_candidates": duplicates,
                "total_historical_indexed": self.stream_b.faiss_index.ntotal if self.stream_b.faiss_index else 0
            }
        }
