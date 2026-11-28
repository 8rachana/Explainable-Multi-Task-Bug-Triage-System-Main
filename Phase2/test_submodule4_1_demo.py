"""
Phase 2 - Layer 4 (Sub-Module 1) Verification Script
Tests the Priority Decision & Confidence Calibrator across both:
1. Live LoRA neural model inference with calibration
2. Safety Policy verification (Autonomous Auto-Triage vs Human Escalation)
"""

import os
import sys
import time
import numpy as np

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer4_priority_decision import PriorityDecisionCalibrator, SLA_POLICY

TEST_BUGS = [
    {
        "name": "Live Inference Case 1: Critical JVM Deadlock",
        "text": """Fatal JVM crash on startup with NullPointerException
Component: Core Runtime
Description: Eclipse freezes and terminates abruptly during workbench startup. Deadlock occurs in WorkerThread:
java.lang.NullPointerException: Cannot invoke method on null pointer
    at org.eclipse.core.internal.runtime.InternalPlatform.start(InternalPlatform.java:312)
All users are completely blocked from starting the IDE. High severity emergency fix required."""
    },
    {
        "name": "Live Inference Case 2: UI Highlighting Preference",
        "text": """Preference page dialog does not remember custom color scheme
Component: UI
Description: Selecting a custom syntax highlighting theme in the preferences dialog resets to the default colors after restarting the workspace."""
    }
]

# Policy Stress-Test Vectors across all Enterprise Triage Regimes
POLICY_BENCHMARKS = [
    {
        "regime": "Regime A: High-Confidence Critical Incident (Target: AUTO_TRIAGE_APPROVED)",
        "probs": np.array([0.03, 0.82, 0.09, 0.04, 0.02]),  # P2 @ 82%
        "expected_status": "AUTO_TRIAGE_APPROVED"
    },
    {
        "regime": "Regime B: High-Confidence Documentation Defect (Target: AUTO_TRIAGE_APPROVED)",
        "probs": np.array([0.01, 0.02, 0.05, 0.12, 0.80]),  # P5 @ 80%
        "expected_status": "AUTO_TRIAGE_APPROVED"
    },
    {
        "regime": "Regime C: Borderline Ambiguity Between P2 & P3 (Target: FLAGGED_FOR_HUMAN_REVIEW)",
        "probs": np.array([0.05, 0.44, 0.41, 0.07, 0.03]),  # Margin = 3% < 15% threshold
        "expected_status": "FLAGGED_FOR_HUMAN_REVIEW"
    },
    {
        "regime": "Regime D: Highly Diffuse / Out-of-Distribution Bug (Target: FLAGGED_FOR_HUMAN_REVIEW)",
        "probs": np.array([0.22, 0.21, 0.20, 0.19, 0.18]),  # Flat entropy > 0.95
        "expected_status": "FLAGGED_FOR_HUMAN_REVIEW"
    }
]

def run_layer4_submodule1_verification():
    print("=" * 88)
    print("PHASE 2 - LAYER 4 (SUB-MODULE 1): PRIORITY DECISION & CONFIDENCE CALIBRATOR")
    print("=" * 88)

    calibrator = PriorityDecisionCalibrator(
        temperature=1.05,
        min_confidence_threshold=0.50,
        min_margin_threshold=0.15,
        max_uncertainty_threshold=0.65
    )

    # ---------------------------------------------------------
    # PART 1: LIVE NEURAL INFERENCE + CALIBRATION
    # ---------------------------------------------------------
    print("\n" + "#" * 88)
    print("PART 1: LIVE LORA NEURAL INFERENCE WITH SOFTMAX TEMPERATURE CALIBRATION")
    print("#" * 88)

    for i, test in enumerate(TEST_BUGS, 1):
        print(f"\n[LIVE RUN {i}/{len(TEST_BUGS)}] -> {test['name']}")
        print("-" * 88)
        lines = test["text"].strip().split("\n")
        print("Bug Summary: " + lines[0])

        t0 = time.time()
        res = calibrator.calibrate_and_decide(test["text"])
        lat = (time.time() - t0) * 1000

        flag_str = "[AUTO-APPROVED]" if not res["needs_human_triage"] else "[FLAGGED FOR HUMAN TRIAGE]"
        print(f"* Predicted Priority   : {res['predicted_priority']} ({res['severity_name']})")
        print(f"* Enterprise Severity  : Rank {res['severity_rank']}/5 | Target SLA: {res['target_sla']}")
        print(f"* Confidence Score     : {res['confidence_pct']}% (Top-2: {res['top2_priority']} @ {res['top2_confidence_pct']}%, Margin: +{res['prediction_margin_pct']}%)")
        print(f"* Normalized Entropy   : {res['uncertainty_score']:.3f} (Predictive Uncertainty)")
        print(f"* Triage Policy Status : {flag_str} -> {res['triage_status']}")
        print(f"* Escalation Channel   : {res['escalation_channel']}")
        print(f"* Action Guidance      : {res['action_guidance']}")
        print(f"* Decision Latency     : {lat:.2f} ms")

    # ---------------------------------------------------------
    # PART 2: SAFETY POLICY & REGIME VERIFICATION
    # ---------------------------------------------------------
    print("\n" + "#" * 88)
    print("PART 2: ENTERPRISE SAFETY POLICY & HUMAN-IN-THE-LOOP REGIME BENCHMARKS")
    print("#" * 88)

    classes = ["P1", "P2", "P3", "P4", "P5"]
    for i, bench in enumerate(POLICY_BENCHMARKS, 1):
        print(f"\n[BENCHMARK {i}/4] {bench['regime']}")
        print("-" * 88)
        
        probs = bench["probs"]
        uncertainty = calibrator.compute_normalized_entropy(probs)
        sorted_indices = np.argsort(-probs)
        sorted_pairs = [(classes[idx], float(probs[idx])) for idx in sorted_indices]
        
        status, reason, needs_human = calibrator.evaluate_triage_decision(sorted_pairs, uncertainty)
        top1_p, top1_val = sorted_pairs[0]
        top2_p, top2_val = sorted_pairs[1]
        sla_info = SLA_POLICY[top1_p]

        assert status == bench["expected_status"], f"Expected {bench['expected_status']} but got {status}"

        verdict_icon = "[AUTO-PASS]" if not needs_human else "[HUMAN-FLAG]"
        print(f"* Top-1 Prediction     : {top1_p} ({top1_val*100:.1f}%) | Top-2: {top2_p} ({top2_val*100:.1f}%)")
        print(f"* Margin / Uncertainty : Margin: +{(top1_val - top2_val)*100:.1f}% | Shannon Entropy: {uncertainty:.3f}")
        print(f"* Policy Verdict       : {verdict_icon} {status}")
        print(f"* Rationale            : {reason}")
        print(f"* SLA / Escalation     : SLA: {sla_info['target_sla']} -> {sla_info['escalation_channel']}")

    print("\n" + "=" * 88)
    print("ALL SUB-MODULE 4.1 TESTS PASSED SUCCESSFULLY! (Verified Calibration & Safety Policy)")
    print("=" * 88)

if __name__ == "__main__":
    run_layer4_submodule1_verification()
