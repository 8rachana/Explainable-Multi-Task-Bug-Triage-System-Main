"""
Phase 2 - Layer 3: Multi-Task Neural Backbone & Efficient Training
Sub-Module 2: Siamese Sentence-BERT Duplicate Bug Detector
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Implements:
1. Siamese Dual-Branch Sentence-BERT architecture with shared metric weights.
2. Pairwise Cosine Metric Scoring for real-time duplicate confirmation.
3. Calibrated Similarity Thresholding (High >= 80%, Moderate 65-80%, Low < 65%).
4. Batch Candidate Verification integrating with Layer 2 Vector Index.
"""

import os
import sys
import time
import numpy as np
import torch
import torch.nn.functional as F
from typing import Dict, Any, List, Tuple, Optional
from sentence_transformers import SentenceTransformer

class SiameseDuplicateDetector:
    """
    Sub-Module 2 Architecture:
    Siamese Dual-Branch Transformer with Shared Metric Weights.
    """
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        duplicate_threshold: float = 0.75,
        device: Optional[str] = None
    ):
        self.model_name = model_name
        self.duplicate_threshold = duplicate_threshold
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Initializing Siamese Sentence-BERT Backbone: {model_name} on {self.device.upper()}...")
        
        # Pre-trained Siamese weights (trained with MultipleNegativesRankingLoss / CosineSimilarityLoss)
        self.encoder = SentenceTransformer(model_name, device=self.device)

    def encode(self, texts: List[str], batch_size: int = 64) -> np.ndarray:
        """Computes L2-normalized dense sentence embeddings."""
        return self.encoder.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        ).astype(np.float32)

    def evaluate_pair(self, text_a: str, text_b: str) -> Dict[str, Any]:
        """
        Evaluates a pair of bug reports through the Siamese network:
        Computes cosine similarity between normalized vector representations.
        """
        t0 = time.time()
        embeddings = self.encode([text_a, text_b])
        emb_a, emb_b = embeddings[0], embeddings[1]
        
        # Cosine similarity on normalized vectors is simply the dot product
        cosine_sim = float(np.dot(emb_a, emb_b))
        sim_pct = round(max(0.0, cosine_sim) * 100, 2)
        latency_ms = (time.time() - t0) * 1000
        
        is_duplicate = cosine_sim >= self.duplicate_threshold
        
        # Categorize confidence band
        if cosine_sim >= 0.85:
            band = "VERY HIGH CONFIDENCE DUPLICATE"
            verdict = "CONFIRMED DUPLICATE"
        elif cosine_sim >= 0.75:
            band = "HIGH CONFIDENCE DUPLICATE"
            verdict = "LIKELY DUPLICATE"
        elif cosine_sim >= 0.60:
            band = "MODERATE SIMILARITY (RELATED DEFECT)"
            verdict = "RELATED / NOT DIRECT DUPLICATE"
        else:
            band = "LOW SIMILARITY (DISTINCT COMPONENT/ISSUE)"
            verdict = "UNIQUE / NON-DUPLICATE"

        return {
            "cosine_similarity": round(cosine_sim, 4),
            "similarity_pct": sim_pct,
            "threshold": self.duplicate_threshold,
            "is_duplicate": is_duplicate,
            "verdict": verdict,
            "confidence_band": band,
            "latency_ms": round(latency_ms, 2)
        }

    def verify_candidates(self, query_text: str, candidate_bugs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Takes candidate historical bugs from Layer 2 (FAISS/BM25)
        and runs Siamese dual-branch cross-verification.
        """
        if not candidate_bugs:
            return []
            
        candidate_texts = [f"{c.get('title', '')} {c.get('description', '')}" for c in candidate_bugs]
        
        # Compute embeddings in a single batched pass for high throughput
        all_texts = [query_text] + candidate_texts
        all_embs = self.encode(all_texts)
        
        query_emb = all_embs[0]
        candidate_embs = all_embs[1:]
        
        verified_results = []
        for i, cand in enumerate(candidate_bugs):
            cand_emb = candidate_embs[i]
            sim = float(np.dot(query_emb, cand_emb))
            sim_pct = round(max(0.0, sim) * 100, 2)
            
            is_dup = sim >= self.duplicate_threshold
            
            cand_res = dict(cand)
            cand_res.update({
                "siamese_similarity": round(sim, 4),
                "siamese_similarity_pct": sim_pct,
                "is_duplicate_verified": is_dup,
                "siamese_verdict": "CONFIRMED DUPLICATE" if sim >= 0.80 else ("RELATED DEFECT" if sim >= 0.60 else "DISTINCT")
            })
            verified_results.append(cand_res)
            
        # Sort by Siamese similarity descending
        verified_results.sort(key=lambda x: x["siamese_similarity"], reverse=True)
        return verified_results
