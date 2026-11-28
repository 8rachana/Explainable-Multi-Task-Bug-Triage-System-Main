"""
Phase 2 - Layer 3 (Sub-Module 2) Verification Script
Tests Siamese Sentence-BERT Duplicate Bug Detection across diverse bug pairs.
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer3_siamese_detector import SiameseDuplicateDetector

PAIR_TESTS = [
    {
        "name": "TEST PAIR 1: Highly Likely Duplicate Bug Reports (CVS / Team)",
        "expected": "CONFIRMED DUPLICATE",
        "bug_a": """Synchronize with CVS repository fails with internal comparison error
Component: Team
Description: When synchronizing a local project with CVS repository, comparing with a remote branch document fails with an IO error. The repository view does not show updated files.""",
        "bug_b": """Internal error when comparing with CVS repository during synchronize
Component: Team
Description: Comparing local file with remote stream in CVS synchronizer throws an internal comparison exception: IO Error occurred."""
    },
    {
        "name": "TEST PAIR 2: Semantically Related Bugs in Same Component (UI / Preferences)",
        "expected": "RELATED DEFECT (MODERATE SIMILARITY)",
        "bug_a": """Preference dialog window does not remember custom color scheme
Component: UI
Description: Selecting a custom syntax highlighting theme in the preferences dialog resets to default colors after restart.""",
        "bug_b": """PreferencePage button bar should not make buttons equal width
Component: UI
Description: In the preference page layout, all action buttons are forced to equal width regardless of label length."""
    },
    {
        "name": "TEST PAIR 3: Completely Distinct Defects Across Different Subsystems",
        "expected": "UNIQUE / NON-DUPLICATE",
        "bug_a": """NullPointerException in JDT ProblemHandler during compilation
Component: Compiler / JDT
Description: Compiler crashes when encountering unresolved type hierarchies in batch build.""",
        "bug_b": """Typo in API javadoc documentation for IWorkspaceRoot
Component: Documentation
Description: In the interface description for IWorkspaceRoot, the word asynchronous is misspelled in the header."""
    }
]

def run_submodule2_demo():
    print("=" * 80)
    print("PHASE 2 - LAYER 3 (SUB-MODULE 2): SIAMESE SENTENCE-BERT DUPLICATE DETECTOR")
    print("=" * 80)
    
    detector = SiameseDuplicateDetector(model_name="all-MiniLM-L6-v2", duplicate_threshold=0.75)
    
    for i, test in enumerate(PAIR_TESTS, 1):
        print(f"\n[{i}/{len(PAIR_TESTS)}] {test['name']}")
        print(f"Target Expectation: {test['expected']}")
        print("-" * 80)
        print(f"Bug A: {test['bug_a'].splitlines()[0]}")
        print(f"Bug B: {test['bug_b'].splitlines()[0]}")
        
        res = detector.evaluate_pair(test["bug_a"], test["bug_b"])
        
        print("\n* SIAMESE DETECTOR OUTPUT:")
        print(f"  • Cosine Similarity  : {res['cosine_similarity']:.4f} ({res['similarity_pct']:.1f}% Match)")
        print(f"  • Decision Threshold : >= {res['threshold']:.2f}")
        print(f"  • Duplicate Status   : {'[DUPLICATE DETECTED]' if res['is_duplicate'] else '[UNIQUE REPORT]'}")
        print(f"  • Final Verdict      : {res['verdict']}")
        print(f"  • Confidence Band    : {res['confidence_band']}")
        print(f"  • Pairwise Latency   : {res['latency_ms']:.2f} ms")
        print("=" * 80)

if __name__ == "__main__":
    run_submodule2_demo()
