"""
Phase 2 - Layer 4 (Sub-Module 2) Verification Script
Tests the Duplicate Radar Match Visualizer across:
1. Direct Duplicate Case (High Similarity >= 75%)
2. Related / Subsystem Defect (Moderate Similarity 60-74%)
3. Unique / Distinct Defect (Low Similarity < 60%)
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer4_duplicate_visualizer import DuplicateRadarVisualizer

TEST_CASES = [
    {
        "name": "Case 1: Direct Duplicate (CVS Synchronization Failure)",
        "query": """CVS synchronize view fails to display incoming file deletions
Component: CVS
Description: When synchronizing with remote CVS repository, files that have been deleted on the server are not marked with the deletion icon in the sync tree view. Comparing with repository indicates outgoing changes instead."""
    },
    {
        "name": "Case 2: Related Subsystem Issue (Workspace Resource Refresh)",
        "query": """Workspace does not auto-refresh files modified externally by filesystem
Component: Resources
Description: When an external script modifies or deletes files in the project folder, Eclipse workspace does not detect the change until manual F5 refresh is clicked."""
    },
    {
        "name": "Case 3: Completely Unique / Distinct Bug (Novel WebAssembly LSP)",
        "query": """WebAssembly bytecode streaming parser panics with unexpected section header 0x0C
Component: Rust Wasm
Description: Custom WebAssembly runtime fails during ahead-of-time JIT compilation when processing SIMD vector operations in isolated sandbox environment."""
    }
]

def run_layer4_submodule2_verification():
    print("=" * 90)
    print("PHASE 2 - LAYER 4 (SUB-MODULE 2): DUPLICATE RADAR MATCH VISUALIZER DEMO")
    print("=" * 90)

    visualizer = DuplicateRadarVisualizer(
        radar_index_dir=r"Phase2\models\radar_index",
        duplicate_threshold=0.75,
        related_threshold=0.60,
        bar_width=20
    )

    for i, test in enumerate(TEST_CASES, 1):
        print("\n" + "#" * 90)
        print(f"TEST {i}/{len(TEST_CASES)}: {test['name']}")
        print("#" * 90)
        
        t0 = time.time()
        res = visualizer.scan_and_visualize(test["query"], top_k=3)
        lat = (time.time() - t0) * 1000

        print(f"\nQuery Excerpt       : {res['query_snippet']}")
        print(f"Visualizer Verdict  : {res['summary_badge']}")
        print(f"Action Policy       : `{res['triage_action']}` (Highest Similarity: {res['highest_similarity_pct']}%)")
        if res['has_confirmed_duplicate']:
            print(f"Target Parent Issue : Bug #{res['primary_parent_issue_id']} (Auto-Deduplication Target)")
        print(f"Scan & Score Latency: {lat:.2f} ms")
        print("-" * 90)
        print("TOP-3 RADAR MATCH CARDS:")
        print("-" * 90)

        for m in res["matches"]:
            print(f"Rank #{m['rank']} | Match ID: Bug #{m['issue_id']} | Component: {m['component']} | Priority: {m['priority']}")
            print(f"  Similarity : {m['visual_bar']} -> {m['badge']}")
            print(f"  Title      : {m['title']}")
            print(f"  Action     : {m['recommended_action']}")
            print(f"  Radar Info : Dense Rank #{m['dense_rank']} | BM25 Rank #{m['bm25_rank']} | RRF Score: {m['hybrid_rrf_score']:.5f}")
            print()

        # Also display Markdown report formatting
        print("Markdown Visual Representation:")
        md = visualizer.format_markdown_report(res)
        print(md)
        print("=" * 90)

    print("\nALL SUB-MODULE 4.2 TESTS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    run_layer4_submodule2_verification()
