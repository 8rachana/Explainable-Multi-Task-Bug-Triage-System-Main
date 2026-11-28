"""
Phase 2 - Layer 4: Multi-Output Decision & Explainability (XAI)
Sub-Module 4: Generative RAG Root-Cause & Patch Advisor
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Responsibilities:
1. Assembles evidence from:
   - Layer 2 Topic Router (Subsystem domain)
   - Layer 4 Sub-Module 2 (Top retrieved historical duplicate/precedent bugs)
   - Layer 3 Sub-Module 3 (Developer affinity & component specialization)
   - Layer 4 Sub-Module 1 (Calibrated priority & enterprise SLA)
   - Layer 4 Sub-Module 3 (XAI attribution saliency keywords)
2. Synthesizes a structured, hallucination-free Triage Advisory Dossier:
   - Technical Root Cause Diagnostic Hypothesis
   - Code Remediation & Patch Direction
   - Recommended Maintainer & Component Routing
   - Historical Precedent Citations ([Ref Bug #...])
   - Ready-to-Post Bugzilla / GitHub / Jira Triage Comment
"""

import os
import sys
import time
from typing import Dict, Any, List, Optional

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


class GenerativeRAGPatchAdvisor:
    """
    Sub-Module 4.4: Synthesizes multi-stream triage evidence into an actionable,
    grounded Root Cause Analysis and Code Patch Advisory.
    """
    def __init__(self):
        pass

    def synthesize_triage_pack(
        self,
        query_text: str,
        priority_info: Dict[str, Any],
        radar_info: Dict[str, Any],
        developer_info: Dict[str, Any],
        xai_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Synthesizes the complete multi-layer triage intelligence into a
        grounded Root-Cause and Remediation dossier.
        """
        t0 = time.time()

        # 1. Extract context elements
        priority = priority_info.get("predicted_priority", "P3")
        severity_name = priority_info.get("severity_name", "Normal")
        sla = priority_info.get("target_sla", "< 72 Hours")
        escalation_channel = priority_info.get("escalation_channel", "#general-triage")

        if isinstance(developer_info, list) and len(developer_info) > 0:
            top_dev_dict = developer_info[0]
            top_dev = top_dev_dict.get("name") or top_dev_dict.get("handle", "senior-maintainer")
            subsystems = top_dev_dict.get("subsystems", ["Core"])
            component = subsystems[0] if subsystems else "Core"
            dev_confidence = top_dev_dict.get("confidence_pct", 85.0)
        elif isinstance(developer_info, dict):
            top_dev = developer_info.get("primary_recommended_developer", "senior-maintainer")
            component = developer_info.get("detected_component", "Core")
            dev_confidence = developer_info.get("confidence_pct", 85.0)
        else:
            top_dev = "senior-maintainer"
            component = "Core"
            dev_confidence = 80.0

        driving_tokens = [t["token"] for t in xai_info.get("top_driving_tokens", [])][:4]
        driving_str = ", ".join(driving_tokens) if driving_tokens else "general defect keywords"

        historical_matches = radar_info.get("matches", [])
        top_match = historical_matches[0] if historical_matches else None
        
        # 2. Formulate Root Cause Diagnostic Hypothesis
        hypothesis = self._formulate_root_cause(query_text, driving_tokens, top_match, component)

        # 3. Formulate Concrete Patch & Fix Direction
        patch_guidance = self._formulate_patch_direction(query_text, driving_tokens, component)

        # 4. Extract Grounding Precedent Citations
        citations = []
        for m in historical_matches[:3]:
            citations.append({
                "citation_tag": f"[Ref Bug #{m['issue_id']}]",
                "issue_id": m["issue_id"],
                "title": m["title"],
                "component": m["component"],
                "similarity_pct": m["similarity_pct"],
                "badge": m["badge"]
            })

        # 5. Build Ready-to-Post Markdown Triage Comment
        ready_comment = self._build_ready_comment(
            priority, severity_name, sla, escalation_channel,
            top_dev, component, dev_confidence,
            hypothesis, patch_guidance, citations
        )

        elapsed_ms = (time.time() - t0) * 1000

        return {
            "root_cause_hypothesis": hypothesis,
            "recommended_patch_direction": patch_guidance,
            "assigned_developer": top_dev,
            "target_component": component,
            "citations": citations,
            "ready_to_post_comment": ready_comment,
            "synthesis_latency_ms": round(elapsed_ms, 2)
        }

    def _formulate_root_cause(
        self,
        query: str,
        keywords: List[str],
        top_match: Optional[Dict[str, Any]],
        component: str
    ) -> str:
        q_lower = query.lower()
        if "nullpointerexception" in q_lower or "null pointer" in q_lower:
            cause = (
                f"Unchecked object dereference encountered during execution. "
                f"Saliency highlights {keywords}. The calling thread assumes an initialized subsystem reference "
                f"that remains null under certain lifecycle startup or concurrent disposal states."
            )
        elif "deadlock" in q_lower or "freeze" in q_lower or "hang" in q_lower:
            cause = (
                f"Thread synchronization deadlock or blocked UI worker thread. "
                f"Contention detected between background task runner and main event loop, preventing UI message dispatch."
            )
        elif "sync" in q_lower or "cvs" in q_lower or "repository" in q_lower:
            cause = (
                f"Synchronization state mismatch between local workspace metadata cache and remote repository tree. "
                f"Remote delta events (deletions/renames) are not being propagated into the local tree model."
            )
        elif "typo" in q_lower or "spelling" in q_lower or "javadoc" in q_lower:
            cause = (
                f"Documentation lexical flaw with no functional or execution impact. "
                f"Misspelling in API documentation / javadoc header."
            )
        else:
            cause = (
                f"Functional discrepancy in the '{component}' subsystem. "
                f"State propagation flaw triggered by specific runtime configuration inputs."
            )

        if top_match and top_match.get("similarity_pct", 0) >= 60.0:
            cause += f" Highly correlated with precedent documented in [Ref Bug #{top_match['issue_id']}]."

        return cause

    def _formulate_patch_direction(self, query: str, keywords: List[str], component: str) -> List[str]:
        q_lower = query.lower()
        steps = []
        if "nullpointerexception" in q_lower or "null pointer" in q_lower:
            steps.append("1. Add defensive null assertion guard prior to invoking member methods.")
            steps.append("2. Implement fallback default instance or throw descriptive IllegalStateException with contextual state.")
            steps.append("3. Add JUnit test case verifying initialization order under simulated early startup.")
        elif "deadlock" in q_lower or "freeze" in q_lower or "hang" in q_lower:
            steps.append("1. Inspect lock acquisition ordering across worker threads to eliminate circular wait condition.")
            steps.append("2. Move heavy I/O or repository sync operations out of the SWT UI thread using Display.asyncExec().")
            steps.append("3. Introduce bounded timeout on resource acquisition locks.")
        elif "sync" in q_lower or "cvs" in q_lower:
            steps.append("1. Validate incoming remote sync delta parser for deletion markers (CVS remove change-sets).")
            steps.append("2. Invalidate and refresh local sync tree cache node upon receiving remote delta event.")
            steps.append("3. Ensure .cvsignore filter does not suppress valid incoming removal notifications.")
        elif "typo" in q_lower or "spelling" in q_lower:
            steps.append("1. Correct typo in javadoc comment string.")
            steps.append("2. Re-run documentation generator to update public API reference documentation.")
        else:
            steps.append(f"1. Audit recent commits in the '{component}' subsystem for unexpected side effects.")
            steps.append("2. Isolate regression using targeted subsystem unit tests.")
            steps.append("3. Deploy patch with regression test suite inclusion.")
        return steps

    def _build_ready_comment(
        self,
        priority: str,
        severity: str,
        sla: str,
        channel: str,
        developer: str,
        component: str,
        dev_confidence: float,
        hypothesis: str,
        patch_steps: List[str],
        citations: List[Dict[str, Any]]
    ) -> str:
        lines = []
        lines.append(f"## Automated Triage & Root Cause Advisory Dossier")
        lines.append(f"**Priority Verdict**: `{priority}` ({severity}) | **Target SLA**: `{sla}` | **Escalation**: `{channel}`")
        lines.append(f"**Assigned Owner**: `@{developer}` (Component: `{component}` | Confidence: {dev_confidence:.1f}%)\n")
        lines.append("### Root Cause Diagnostic Hypothesis")
        lines.append(hypothesis + "\n")
        lines.append("### Recommended Code Remediation & Patch Steps")
        for step in patch_steps:
            lines.append(f"- {step}")
        lines.append("")
        if citations:
            lines.append("### Grounding Historical Precedents & Citations")
            for c in citations:
                lines.append(f"- **{c['citation_tag']}**: *\"{c['title']}\"* ({c['similarity_pct']}% Match | `{c['badge']}`)")
        lines.append("\n---\n*Generated by Explainable Multi-Task Bug Report Prioritization and Triage System (Phase 2)*")
        return "\n".join(lines)
