"""
Phase 2 - Layer 4: Multi-Output Decision & Explainability (XAI)
Sub-Module 2: Duplicate Radar Match Visualizer
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Responsibilities:
1. Connects Layer 2 Stream B Hybrid Radar (FAISS + BM25 + RRF) with Layer 3 Siamese Sentence-BERT.
2. Re-scores top candidates via dual-branch Siamese cosine metric.
3. Generates ASCII / graphical similarity progress bars.
4. Generates triaging action badges:
   - [CONFIRMED DUPLICATE] (>= 75%) -> Auto-link & suggest merge.
   - [RELATED DEFECT] (60-74%) -> Cross-link issue in ticket tracker.
   - [DISTINCT DEFECT] (< 60%) -> Independent ticket triage.
5. Produces enterprise-grade structured JSON payload and formatted Markdown / CLI cards.
"""

import os
import sys
import time
from typing import Dict, Any, List, Optional, Tuple

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer2_dual_stream import StreamBHybridRadar
from Phase2.layer3_siamese_detector import SiameseDuplicateDetector


class DuplicateRadarVisualizer:
    """
    Sub-Module 4.2: Real-Time Duplicate Radar Match Visualizer.
    Fuses dual-stream hybrid retrieval with Siamese neural cross-verification
    and renders visual similarity metrics.
    """
    def __init__(
        self,
        radar_index_dir: str = r"Phase2\models\radar_index",
        siamese_detector: Optional[SiameseDuplicateDetector] = None,
        duplicate_threshold: float = 0.75,
        related_threshold: float = 0.60,
        bar_width: int = 20
    ):
        self.duplicate_threshold = duplicate_threshold
        self.related_threshold = related_threshold
        self.bar_width = bar_width

        # 1. Initialize Hybrid Radar Store
        print("[Visualizer] Connecting to Hybrid Retrieval Radar Index...")
        self.radar = StreamBHybridRadar()
        if os.path.exists(radar_index_dir):
            self.radar.load(radar_index_dir)
            print(f"[Visualizer] Loaded Radar Index ({self.radar.faiss_index.ntotal:,} bugs indexed)")
        else:
            raise FileNotFoundError(f"Radar index directory not found at {radar_index_dir}")

        # 2. Initialize Siamese Comparator
        if siamese_detector is not None:
            self.siamese = siamese_detector
        else:
            self.siamese = SiameseDuplicateDetector(
                model_name="all-MiniLM-L6-v2",
                duplicate_threshold=duplicate_threshold
            )

    @staticmethod
    def render_progress_bar(percentage: float, width: int = 20) -> str:
        """
        Renders an ASCII progress bar for similarity percentage.
        Example: [████████████████░░░░] 82.5%
        """
        clamped = max(0.0, min(100.0, float(percentage)))
        filled_len = int(round(width * clamped / 100.0))
        empty_len = width - filled_len
        bar = "█" * filled_len + "░" * empty_len
        return f"[{bar}] {clamped:5.1f}%"

    def classify_match(self, similarity: float) -> Tuple[str, str, str]:
        """
        Classifies similarity score into badge, verdict, and action guidance.
        """
        if similarity >= self.duplicate_threshold:
            badge = "[CONFIRMED DUPLICATE]"
            verdict = "DUPLICATE_FOUND"
            action = "Mark as duplicate of parent issue. Consolidate reporter comments."
        elif similarity >= self.related_threshold:
            badge = "[RELATED DEFECT]"
            verdict = "POTENTIAL_DUPLICATE"
            action = "Cross-link issues in tracker. Review for shared root cause / regression."
        else:
            badge = "[DISTINCT ISSUE]"
            verdict = "UNIQUE_BUG"
            action = "Triage as independent issue. Proceed with component assignment."
            
        return badge, verdict, action

    def scan_and_visualize(self, query_text: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Executes end-to-end radar retrieval, Siamese re-ranking, and produces
        visual cards for Top-K duplicate candidates.
        """
        t0 = time.time()
        
        # Step 1: Hybrid Retrieval from Stream B Radar
        candidates = self.radar.search_duplicates(query_text, top_k=top_k)
        
        # Step 2: Siamese Dual-Branch Neural Cross-Verification
        verified_candidates = self.siamese.verify_candidates(query_text, candidates)
        
        total_latency_ms = (time.time() - t0) * 1000

        # Step 3: Format Visual Matches
        formatted_matches = []
        has_confirmed_dup = False
        primary_parent_id = None
        highest_sim = 0.0

        for rank, cand in enumerate(verified_candidates[:top_k], 1):
            sim = cand.get("siamese_similarity", 0.0)
            sim_pct = cand.get("siamese_similarity_pct", sim * 100.0)
            
            if sim > highest_sim:
                highest_sim = sim

            badge, verdict, action = self.classify_match(sim)
            bar = self.render_progress_bar(sim_pct, width=self.bar_width)

            if verdict == "DUPLICATE_FOUND" and not has_confirmed_dup:
                has_confirmed_dup = True
                primary_parent_id = cand.get("issue_id")

            formatted_matches.append({
                "rank": rank,
                "issue_id": cand.get("issue_id"),
                "title": cand.get("title", "No Title"),
                "component": cand.get("component", "Unknown"),
                "priority": cand.get("priority", "P3"),
                "similarity_score": round(sim, 4),
                "similarity_pct": round(sim_pct, 1),
                "visual_bar": bar,
                "badge": badge,
                "verdict": verdict,
                "recommended_action": action,
                "hybrid_rrf_score": cand.get("rrf_score", 0.0),
                "dense_rank": cand.get("dense_rank", "N/A"),
                "bm25_rank": cand.get("bm25_rank", "N/A")
            })

        # Overall Triage Verdict
        if has_confirmed_dup:
            triage_action = "MERGE_AND_CLOSE"
            summary_badge = "[CONFIRMED DUPLICATE DETECTED]"
        elif highest_sim >= self.related_threshold:
            triage_action = "CROSS_LINK_RELATED"
            summary_badge = "[RELATED DEFECTS IDENTIFIED]"
        else:
            triage_action = "TRIAGE_AS_NEW"
            summary_badge = "[UNIQUE DEFECT - NO DUPLICATES]"

        return {
            "query_snippet": query_text.strip().replace("\n", " ")[:120] + "...",
            "triage_action": triage_action,
            "summary_badge": summary_badge,
            "has_confirmed_duplicate": has_confirmed_dup,
            "primary_parent_issue_id": primary_parent_id,
            "highest_similarity_pct": round(highest_sim * 100, 1),
            "match_count": len(formatted_matches),
            "matches": formatted_matches,
            "latency_ms": round(total_latency_ms, 2)
        }

    def format_markdown_report(self, radar_result: Dict[str, Any]) -> str:
        """Generates a clean GitHub/Enterprise Markdown report card."""
        lines = []
        lines.append(f"### {radar_result['summary_badge']}")
        lines.append(f"**Query**: *\"{radar_result['query_snippet']}\"*")
        lines.append(f"**Recommended Action**: `{radar_result['triage_action']}` (Highest Similarity: {radar_result['highest_similarity_pct']}%)")
        lines.append(f"**Radar Search Latency**: {radar_result['latency_ms']:.2f} ms\n")
        
        lines.append("| Rank | Bug ID | Similarity Bar | Match Verdict | Component | Original Title |")
        lines.append("| :---: | :---: | :--- | :---: | :---: | :--- |")
        
        for m in radar_result["matches"]:
            lines.append(
                f"| #{m['rank']} | **#{m['issue_id']}** | `{m['visual_bar']}` | {m['badge']} | `{m['component']}` | {m['title'][:45]} |"
            )
        return "\n".join(lines)
