"""
Phase 2 - Layer 3 (Sub-Module 3) Verification Script
Tests Developer Assignment Recommender across diverse bug reports.
"""

import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer3_developer_recommender import DeveloperAssignmentRecommender

TEST_CASES = [
    {
        "title": "NullPointerException in ProblemHandler during batch compilation",
        "component": "JDT",
        "topic_id": 2, # Topic 2: Compiler & JDT Infrastructure
        "description": "Compiler crashes when building type hierarchy with missing superclass. Unresolved type binding throws NPE in BatchImageBuilder."
    },
    {
        "title": "Preference page wizard window renders off-screen on multi-monitor setup",
        "component": "UI",
        "topic_id": 4, # Topic 4: UI & Presentation Views
        "description": "Opening workbench preference page dialog causes shell layout to render with zero height and bounds outside visible display."
    },
    {
        "title": "Breakpoint in worker thread fails to suspend target VM",
        "component": "Debug",
        "topic_id": 1, # Topic 1: Debugger & Thread Runtime
        "description": "When debugging multi-threaded application, hitting conditional breakpoint in WorkerThread causes thread to freeze without suspending debug view."
    },
    {
        "title": "Synchronize with CVS repository fails with internal comparison error",
        "component": "Team",
        "topic_id": 6, # Topic 6: Team & Version Control
        "description": "Comparing local workspace project with remote branch stream in CVS synchronizer throws IO error comparing document."
    }
]

def run_submodule3_demo():
    print("=" * 80)
    print("PHASE 2 - LAYER 3 (SUB-MODULE 3): DEVELOPER ASSIGNMENT RECOMMENDER DEMO")
    print("=" * 80)
    
    recommender = DeveloperAssignmentRecommender()
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"\n[{i}/{len(TEST_CASES)}] BUG REPORT: {test['title']}")
        print(f"Component: {test['component']} | LDA Subsystem Topic: #{test['topic_id']}")
        print("-" * 80)
        
        t0 = time.time()
        top_devs = recommender.recommend(
            title=test["title"],
            component=test["component"],
            description=test["description"],
            topic_id=test["topic_id"],
            top_k=3
        )
        latency_ms = (time.time() - t0) * 1000
        
        print("TOP-3 RECOMMENDED DEVELOPERS:")
        for rank, dev in enumerate(top_devs, 1):
            print(f"  [{rank}] {dev['name']} ({dev['handle']})")
            print(f"      Role             : {dev['role']}")
            print(f"      Match Confidence : {dev['match_confidence_pct']}%")
            print(f"      Track Record     : {dev['historical_resolved_bugs']} resolved bugs ({dev['fix_rate_pct']}% fix rate)")
            print(f"      Rationale        : {dev['rationale']}")
            
        print(f"\n[LATENCY] Recommendation Execution Time: {latency_ms:.2f} ms")
        print("=" * 80)

if __name__ == "__main__":
    run_submodule3_demo()
