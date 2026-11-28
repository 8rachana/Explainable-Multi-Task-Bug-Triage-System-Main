"""
Phase 2 - Layer 3 (Sub-Module 1) Verification Script
Tests the Cost-Sensitive Priority Classifier (LoRA + Focal Loss) on diverse priority defects.
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer3_priority_classifier import Phase2PriorityClassifier

ADAPTER_DIR = r"Phase2\models\lora_priority_adapters"

TEST_CASES = [
    {
        "expected": "P1 (Blocker / Showstopper)",
        "text": """Fatal JVM crash on startup with NullPointerException
Component: Core Runtime
Description: Eclipse freezes and terminates abruptly during workbench startup. Deadlock occurs in WorkerThread:
java.lang.NullPointerException: Cannot invoke method on null pointer
    at org.eclipse.core.internal.runtime.InternalPlatform.start(InternalPlatform.java:312)
All users are completely blocked from starting the IDE. High severity emergency fix required."""
    },
    {
        "expected": "P2 (Critical / Major)",
        "text": """Breakpoints in multi-threaded debugging do not suspend VM
Component: Debug
Description: When debugging multi-threaded Java applications, hitting a breakpoint fails to suspend the target thread. Thread hangs indefinitely in step-over operations."""
    },
    {
        "expected": "P3 (Normal / Standard)",
        "text": """Preference page dialog does not remember custom color scheme
Component: UI
Description: Selecting a custom syntax highlighting theme in the preferences dialog resets to the default colors after restarting the workspace."""
    },
    {
        "expected": "P5 (Trivial / Documentation)",
        "text": """Typo in API javadoc for IWorkspaceRoot interface
Component: Documentation
Description: In the interface description for IWorkspaceRoot, the word 'asynchronous' is misspelled as 'asyncronus' in the first paragraph. No code impact."""
    }
]

def test_priority_classifier():
    print("=" * 80)
    print("PHASE 2 - LAYER 3 (SUB-MODULE 1): COST-SENSITIVE PRIORITY CLASSIFIER DEMO")
    print("=" * 80)
    
    classifier = Phase2PriorityClassifier(
        base_model_name="bert-base-uncased",
        lora_rank=8,
        adapter_dir=ADAPTER_DIR if os.path.exists(ADAPTER_DIR) else None
    )

    for i, test in enumerate(TEST_CASES, 1):
        print(f"\n[{i}/{len(TEST_CASES)}] TEST BUG: Expected Priority -> {test['expected']}")
        print("-" * 80)
        lines = test["text"].strip().split("\n")
        print("Query: " + lines[0])
        print("       " + lines[1])
        
        t0 = time.time()
        res = classifier.predict(test["text"])
        lat = (time.time() - t0) * 1000
        
        print(f"\n* Predicted Priority : {res['predicted_priority']} ({res['confidence_pct']:.1f}% Confidence)")
        print(f"* Description        : {res['description']}")
        print(f"* Class Probabilities: {res['class_probabilities']}")
        print(f"* Latency            : {lat:.2f} ms")
        print("=" * 80)

if __name__ == "__main__":
    test_priority_classifier()
