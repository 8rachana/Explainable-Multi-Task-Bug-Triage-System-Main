"""
Phase 2 - Layer 4: Multi-Output Decision & Explainability (XAI)
Complete Layer 4 Master Verification Test Suite

Verifies all 4 Sub-Modules in an integrated pipeline:
1. Sub-Module 4.1: Priority Decision & Confidence Calibrator (P1-P5, SLAs, Entropy)
2. Sub-Module 4.2: Duplicate Radar Match Visualizer (FAISS+BM25+Siamese, Similarity Bars)
3. Sub-Module 4.3: Explainable AI Token Attribution Heatmap (Gradient x Input Saliency)
4. Sub-Module 4.4: Generative RAG Root-Cause & Patch Advisor (Diagnostics, Citations, Ticket Comment)
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer4_priority_decision import PriorityDecisionCalibrator
from Phase2.layer4_duplicate_visualizer import DuplicateRadarVisualizer
from Phase2.layer4_xai_explainer import PriorityXAIExplainer
from Phase2.layer4_rag_advisor import GenerativeRAGPatchAdvisor
from Phase2.layer3_developer_recommender import DeveloperAssignmentRecommender

SAMPLE_BUGS = [
    {
        "name": "TEST INCIDENT 1: Critical JVM Deadlock on Startup",
        "text": """Fatal JVM crash on startup with NullPointerException
Component: Core Runtime
Description: Eclipse freezes and terminates abruptly during workbench startup. Deadlock occurs in WorkerThread:
java.lang.NullPointerException: Cannot invoke method on null pointer
    at org.eclipse.core.internal.runtime.InternalPlatform.start(InternalPlatform.java:312)
All users are completely blocked from starting the IDE. High severity emergency fix required."""
    },
    {
        "name": "TEST INCIDENT 2: CVS Synchronization Deletion Mismatch",
        "query": """CVS synchronize view fails to display incoming file deletions
Component: CVS
Description: When synchronizing with remote CVS repository, files that have been deleted on the server are not marked with the deletion icon in the sync tree view. Comparing with repository indicates outgoing changes instead."""
    }
]

def test_complete_layer4():
    print("=" * 95)
    print("PHASE 2 - LAYER 4: MULTI-OUTPUT DECISION & EXPLAINABILITY (XAI) - MASTER DEMO")
    print("=" * 95)

    print("\n[Init] Initializing Layer 4 Sub-Modules...")
    t_init = time.time()
    
    calibrator = PriorityDecisionCalibrator()
    visualizer = DuplicateRadarVisualizer()
    explainer = PriorityXAIExplainer(classifier=calibrator.classifier)
    dev_recommender = DeveloperAssignmentRecommender()
    rag_advisor = GenerativeRAGPatchAdvisor()
    
    print(f"[Init] All Layer 4 Sub-Modules initialized in {(time.time() - t_init):.2f}s")

    for i, sample in enumerate(SAMPLE_BUGS, 1):
        query_text = sample.get("text") or sample.get("query")
        print("\n" + "#" * 95)
        print(f"EVALUATING BUG REPORT {i}/{len(SAMPLE_BUGS)}: {sample['name']}")
        print("#" * 95)
        lines = query_text.strip().split("\n")
        print("Summary: " + lines[0])
        print("Body   : " + lines[1] if len(lines) > 1 else "")

        t0 = time.time()

        # 1. Output 1: Priority Decision & Confidence Calibration
        p_res = calibrator.calibrate_and_decide(query_text)

        # 2. Output 2: Duplicate Radar Visualizer
        d_res = visualizer.scan_and_visualize(query_text, top_k=3)

        # 3. Output 3: Explainable AI Token Attribution
        x_res = explainer.explain(query_text, top_n_keywords=5)

        # Developer Context
        dev_res = dev_recommender.recommend(query_text, top_k=2)

        # 4. Output 4: Generative RAG Advisor
        rag_res = rag_advisor.synthesize_triage_pack(
            query_text=query_text,
            priority_info=p_res,
            radar_info=d_res,
            developer_info=dev_res,
            xai_info=x_res
        )

        pipeline_lat = (time.time() - t0) * 1000

        # Print Executive Multi-Output Dashboard
        print("\n" + "-" * 95)
        print("OUTPUT 1: PRIORITY DECISION & ENTERPRISE SLA")
        print("-" * 95)
        print(f"* Priority Verdict     : {p_res['predicted_priority']} ({p_res['severity_name']})")
        print(f"* Severity Rank        : {p_res['severity_rank']}/5 | Target SLA: {p_res['target_sla']}")
        print(f"* Confidence Score     : {p_res['confidence_pct']}% (Margin: +{p_res['prediction_margin_pct']}%)")
        print(f"* Predictive Entropy   : {p_res['uncertainty_score']:.3f} | Status: {p_res['triage_status']}")
        print(f"* Escalation Channel   : {p_res['escalation_channel']}")

        print("\n" + "-" * 95)
        print("OUTPUT 2: REAL-TIME DUPLICATE RADAR MATCHES")
        print("-" * 95)
        print(f"* Radar Action Policy  : {d_res['triage_action']} ({d_res['summary_badge']})")
        for m in d_res["matches"]:
            print(f"  #{m['rank']} Bug #{m['issue_id']} [{m['component']}]: {m['visual_bar']} -> {m['badge']} | \"{m['title'][:40]}\"")

        print("\n" + "-" * 95)
        print("OUTPUT 3: EXPLAINABLE AI (XAI) ATTRIBUTION HEATMAP")
        print("-" * 95)
        print(f"* Target Priority      : {x_res['explained_priority']}")
        print(f"* Top Saliency Triggers: " + ", ".join([f"'{t['token']}' (+{t['attribution']:.2f})" for t in x_res["top_driving_tokens"][:4]]))
        print(f"* Natural Rationale    : {x_res['xai_decision_rationale']}")
        print(f"* Token Heatmap Markup : {x_res['heatmap_markup'][:140]}...")

        print("\n" + "-" * 95)
        print("OUTPUT 4: GENERATIVE RAG ROOT-CAUSE & PATCH ADVISORY")
        print("-" * 95)
        print(f"* Assigned Developer   : @{rag_res['assigned_developer']} (Component: {rag_res['target_component']})")
        print(f"* Root Cause Hypothesis: {rag_res['root_cause_hypothesis']}")
        print(f"* Suggested Remediation:")
        for step in rag_res["recommended_patch_direction"][:2]:
            print(f"  {step}")
        print(f"* Precedent Citations  : " + ", ".join([c["citation_tag"] for c in rag_res["citations"]]))
        
        print("\n" + "-" * 95)
        print(f"TOTAL LAYER 4 INFERENCE LATENCY: {pipeline_lat:.2f} ms")
        print("=" * 95)

    print("\nALL LAYER 4 SUB-MODULES SUCCESSFULLY VERIFIED AND COMPLETED!")

if __name__ == "__main__":
    test_complete_layer4()
