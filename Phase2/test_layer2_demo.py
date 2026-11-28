"""
Phase 2 - Layer 2 Verification & Demonstration Script
Executes Stream A (LDA Topic Routing + Context Length Analysis)
and Stream B (Meta FAISS + BM25 Hybrid Duplicate Radar) on sample bug reports.
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer2_dual_stream import Layer2DualStreamEngine

LDA_PATH = r"Base_Main\extracted\lda.pkl"
VEC_PATH = r"Base_Main\extracted\vec.pkl"
RADAR_DIR = r"Phase2\models\radar_index"

SAMPLE_BUGS = [
    {
        "name": "Sample Bug 1: Java Compiler Stack Trace (JDT / Crash)",
        "text": """NullPointerException in ProblemHandler during compilation
Component: JDT/Core
Description: When compiling a project with missing class dependencies, the compiler crashes with:
java.lang.NullPointerException
    at org.eclipse.jdt.internal.compiler.problem.ProblemHandler.handle(ProblemHandler.java:142)
    at org.eclipse.jdt.internal.compiler.Compiler.compile(Compiler.java:312)
    at org.eclipse.jdt.internal.core.builder.AbstractImageBuilder.compile(AbstractImageBuilder.java:214)
    at org.eclipse.jdt.internal.core.builder.BatchImageBuilder.build(BatchImageBuilder.java:58)
Expected behavior: The compiler should gracefully report unresolved type errors instead of throwing a fatal NullPointerException."""
    },
    {
        "name": "Sample Bug 2: UI Preference Dialog Glitch",
        "text": """Preference page dialog window does not remember layout bounds
Component: UI
Description: Opening the General -> Appearance preference page causes the wizard dialog window to render off-screen or with zero width on multi-monitor setups. User cannot click the OK or Apply button."""
    },
    {
        "name": "Sample Bug 3: CVS Repository Synchronization Failure",
        "text": """Synchronize with CVS repository fails with internal comparison error
Component: Team
Description: When synchronizing a local project with CVS repository, comparing with a remote branch document fails with an IO error. The repository view does not indicate deleted resources."""
    }
]

def run_layer2_demo():
    print("=" * 80)
    print("PHASE 2 - LAYER 2 DUAL-STREAM RETRIEVAL & FEATURE EXTRACTION DEMO")
    print("=" * 80)
    
    engine = Layer2DualStreamEngine(
        lda_path=LDA_PATH,
        vec_path=VEC_PATH,
        radar_index_dir=RADAR_DIR if os.path.exists(RADAR_DIR) else None
    )
    
    for i, sample in enumerate(SAMPLE_BUGS, 1):
        print(f"\n[{i}/3] TESTING: {sample['name']}")
        print("-" * 80)
        print("QUERY TEXT PREVIEW:")
        lines = sample["text"].strip().split("\n")
        print("  " + "\n  ".join(lines[:3]) + ("..." if len(lines) > 3 else ""))
        
        t0 = time.time()
        result = engine.process(sample["text"], top_k_duplicates=3)
        latency_ms = (time.time() - t0) * 1000
        
        stream_a = result["stream_a"]
        stream_b = result["stream_b"]
        
        # Display Stream A Results
        print("\n>> STREAM A: Subsystem Topic Routing & Context Window Analysis:")
        topic = stream_a["topic_assignment"]
        ctx = stream_a["context_window_metrics"]
        print(f"  * Assigned Subsystem : {topic['topic_name']}")
        print(f"  * Routing Confidence : {topic['confidence'] * 100:.2f}%")
        print(f"  * Word / Token Count : {ctx['word_count']} words (~{ctx['estimated_token_count']} tokens)")
        print(f"  * Stack Trace Present: {'YES (Preserved by ModernBERT 8k)' if ctx['stack_trace_detected'] else 'No'}")
        print(f"  * 8k Window Used     : {ctx['context_utilization_8k_pct']}% of 8,192 capacity")
        
        # Display Stream B Results
        print("\n>> STREAM B: Hybrid Retrieval Radar (Meta FAISS + BM25 via RRF):")
        dups = stream_b["duplicate_candidates"]
        if not dups:
            print("  (Radar index not loaded or empty)")
        else:
            for rank, dup in enumerate(dups, 1):
                print(f"  [{rank}] Bug #{dup['issue_id']} [{dup['priority']}] (Subsystem: {dup['component']})")
                print(f"      Similarity Match : {dup['similarity_pct']:.1f}% | RRF Combined Score: {dup['rrf_score']:.5f}")
                print(f"      Historical Title : {dup['title'][:75]}")
                print(f"      Ranks in Stores  : Dense Rank #{dup['dense_rank']} | BM25 Rank #{dup['bm25_rank']}")
                
        print(f"\n[LATENCY] Layer 2 Dual-Stream Processing Latency: {latency_ms:.2f} ms")
        print("=" * 80)

if __name__ == "__main__":
    run_layer2_demo()
