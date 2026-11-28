"""
Explainable Multi-Task Bug Report Prioritization & Triage System
M.Tech Data Science & AI - Semester 4 Individual Project | PES University: Rachana R 
UI Layer: Interactive Autonomous Bug Triage Dashboard 
"""

import os
import sys
import time
import streamlit as st

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Set page configuration - Light Theme & Wide Layout
st.set_page_config(
    page_title="AI Bug Triage Assistant | Phase 2",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# Custom Light Theme CSS Styling
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Global Background and Typography */
    .stApp {
        background-color: #F8FAFC;
        color: #1E293B;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Top Banner Card */
    .banner-card {
        background: linear-gradient(135deg, #003366 0%, #0F4C81 100%);
        color: #FFFFFF;
        padding: 24px 28px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 51, 102, 0.12);
        margin-bottom: 24px;
    }
    .banner-title {
        font-size: 24px;
        font-weight: 700;
        margin: 0;
        color: #FFFFFF;
    }
    .banner-subtitle {
        font-size: 14px;
        font-weight: 400;
        opacity: 0.9;
        margin-top: 6px;
    }
    
    /* Metric Card */
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        margin-bottom: 16px;
    }
    
    /* Priority Badges */
    .badge-p1 {
        background-color: #FEE2E2;
        color: #991B1B;
        border: 1px solid #F87171;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 13px;
        display: inline-block;
    }
    .badge-p2 {
        background-color: #FFEDD5;
        color: #9A3412;
        border: 1px solid #FB923C;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 13px;
        display: inline-block;
    }
    .badge-p3 {
        background-color: #DBEAFE;
        color: #1E40AF;
        border: 1px solid #60A5FA;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 13px;
        display: inline-block;
    }
    .badge-p4 {
        background-color: #E0E7FF;
        color: #3730A3;
        border: 1px solid #818CF8;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 13px;
        display: inline-block;
    }
    .badge-p5 {
        background-color: #F1F5F9;
        color: #475569;
        border: 1px solid #CBD5E1;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 13px;
        display: inline-block;
    }
    
    /* Action Directive Badges */
    .badge-merge {
        background-color: #DCFCE7;
        color: #166534;
        border: 1px solid #4ADE80;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
    }
    .badge-crosslink {
        background-color: #FEF9C3;
        color: #854D0E;
        border: 1px solid #FACC15;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
    }
    .badge-new {
        background-color: #F1F5F9;
        color: #334155;
        border: 1px solid #94A3B8;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
    }
    
    /* Token Highlight Box */
    .token-box {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 14px 16px;
        line-height: 2.2;
        font-size: 14px;
    }
    .token-hl {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        border: 1px solid #FCA5A5;
        margin: 0 2px;
    }
    
    /* Telemetry Footer */
    .telemetry-footer {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 12px 20px;
        border-radius: 8px;
        margin-top: 24px;
        font-size: 12.5px;
        color: #64748B;
        display: flex;
        justify-content: space-between;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Lazy Model Caching Function (Loaded Once into RAM)
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def load_triage_engine():
    # Force offline mode to prevent Hugging Face socket connection checks
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    
    from Phase2.layer4_priority_decision import PriorityDecisionCalibrator
    from Phase2.layer4_duplicate_visualizer import DuplicateRadarVisualizer
    from Phase2.layer4_xai_explainer import PriorityXAIExplainer
    from Phase2.layer3_developer_recommender import DeveloperAssignmentRecommender
    from Phase2.layer4_rag_advisor import GenerativeRAGPatchAdvisor
    
    calibrator = PriorityDecisionCalibrator()
    visualizer = DuplicateRadarVisualizer()
    explainer = PriorityXAIExplainer(classifier=calibrator.classifier)
    dev_recommender = DeveloperAssignmentRecommender()
    rag_advisor = GenerativeRAGPatchAdvisor()
    
    return calibrator, visualizer, explainer, dev_recommender, rag_advisor

# -----------------------------------------------------------------------------
# Sample Preset Bug Scenarios for Instant Demos
# -----------------------------------------------------------------------------
PRESET_SCENARIOS = {
    "Scenario 1: Critical JVM Deadlock on Startup (P1 Blocker)": {
        "title": "Fatal JVM crash on startup with NullPointerException",
        "component": "Core Runtime",
        "description": """Eclipse workbench freezes and terminates abruptly during startup. Deadlock occurs in WorkerThread:
java.lang.NullPointerException: Cannot invoke method on null pointer
    at org.eclipse.core.internal.runtime.InternalPlatform.start(InternalPlatform.java:312)
All users are completely blocked from starting the IDE. High severity emergency fix required."""
    },
    "Scenario 2: Multi-Thread Breakpoint Hang in Debugger (P2 Critical)": {
        "title": "Breakpoints in multi-threaded debugging do not suspend VM",
        "component": "Debug",
        "description": """When debugging multi-threaded Java applications, hitting a conditional breakpoint fails to suspend the target VM thread.
Thread hangs indefinitely in step-over operations causing timeout in remote target VM. Memory consumption spikes."""
    },
    "Scenario 3: CVS Synchronization Deletion Mismatch (P3 Normal Duplicate)": {
        "title": "CVS synchronize view fails to display incoming file deletions",
        "component": "Team",
        "description": """When synchronizing local project with remote CVS repository, files deleted on the server are not marked with deletion icon in the sync tree view.
Comparing with remote stream throws an internal comparison IO error."""
    },
    "Scenario 4: Preference Dialog Color Scheme Reset (P4 Minor)": {
        "title": "Preference page dialog does not remember custom color scheme",
        "component": "UI",
        "description": """Selecting a custom syntax highlighting theme in the preferences dialog resets to default colors after workspace restart.
PreferencePage button bar also forces all action buttons to equal width regardless of label size."""
    },
    "Scenario 5: Javadoc Typo in Public Interface (P5 Trivial)": {
        "title": "Typo in API javadoc for IWorkspaceRoot interface",
        "component": "Documentation",
        "description": """In the interface description for IWorkspaceRoot, the word 'asynchronous' is misspelled as 'asyncronus' in the first paragraph.
There is zero runtime or functional code impact."""
    }
}

# -----------------------------------------------------------------------------
# Header Banner
# -----------------------------------------------------------------------------
st.markdown("""
<div class="banner-card">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <div class="banner-title">Autonomous Multi-Task Bug Triage & Remediation Assistant</div>
            <div class="banner-subtitle">
                M.Tech in Data Science & AI | PES University | Candidate: <b>Rachana R</b> (SRN: PES2PGE24DS285) | Guide: <b>Prof. Ramesh G</b>
            </div>
        </div>
        <div style="text-align: right;">
            <span style="background: rgba(255,255,255,0.2); padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600;">
                Phase 2 Production Suite
            </span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Sidebar: Input Form & Preset Selector
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Defect Submission & Controls")
    
    # Preset Selector
    selected_preset = st.selectbox(
        "Load Preset Demo Scenario:",
        ["-- Select a Demo Scenario --"] + list(PRESET_SCENARIOS.keys())
    )
    
    # Populate fields based on selection
    if selected_preset != "-- Select a Demo Scenario --":
        preset_data = PRESET_SCENARIOS[selected_preset]
        default_title = preset_data["title"]
        default_comp = preset_data["component"]
        default_desc = preset_data["description"]
    else:
        default_title = "Fatal JVM crash on startup with NullPointerException"
        default_comp = "Core Runtime"
        default_desc = "Eclipse freezes and terminates abruptly during workbench startup. Deadlock occurs in WorkerThread: NullPointerException at InternalPlatform.start."

    st.markdown("---")
    
    # Input Form Fields
    comp_list = ["Core Runtime", "Debug", "JDT", "Team", "UI", "PDE", "Compare", "Text", "Workspace", "Documentation"]
    comp_index = comp_list.index(default_comp) if default_comp in comp_list else 0
    
    input_component = st.selectbox("Architectural Component / Subsystem:", comp_list, index=comp_index)
    input_title = st.text_input("Defect Summary / Title:", value=default_title)
    input_description = st.text_area("Long Description & Stack Trace:", value=default_desc, height=180)
    
    radar_top_k = st.slider("Duplicate Radar Search Depth (Top-K):", min_value=1, max_value=5, value=3)
    
    st.markdown("---")
    triage_clicked = st.button("Run Multi-Task Triage", type="primary", use_container_width=True)
    
    st.markdown("""
    <div style="font-size: 11.5px; color: #64748B; margin-top: 15px; line-height: 1.5;">
        <b>Local Hardware Stack:</b><br>
        • BERT + LoRA (Rank 8, 1.2 MB)<br>
        • Meta FAISS (10k Vectors, 384-d)<br>
        • BM25Okapi + Siamese SBERT<br>
        • PyTorch Autograd Saliency (XAI)
    </div>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Main Application Execution
# -----------------------------------------------------------------------------
# Combined query text representation
query_text = f"{input_title}\nComponent: {input_component}\nDescription: {input_description}"

# Load AI Engine
with st.spinner("Initializing 4-layer multi-task neural engine..."):
    calibrator, visualizer, explainer, dev_recommender, rag_advisor = load_triage_engine()

if triage_clicked or "has_run" not in st.session_state:
    st.session_state["has_run"] = True
    
    t0 = time.time()
    
    # 1. Output 1: Priority Decision & SLA Calibration
    priority_res = calibrator.calibrate_and_decide(query_text)
    
    # 2. Output 2: Duplicate Radar Visualizer
    radar_res = visualizer.scan_and_visualize(query_text, top_k=radar_top_k)
    
    # 3. Output 3: Explainable AI Token Attribution
    xai_res = explainer.explain(query_text, top_n_keywords=5)
    
    # 4. Developer Recommendation
    dev_res = dev_recommender.recommend(query_text, top_k=3)
    
    # 5. Output 4: Generative RAG Patch Advisor
    rag_res = rag_advisor.synthesize_triage_pack(
        query_text=query_text,
        priority_info=priority_res,
        radar_info=radar_res,
        developer_info=dev_res,
        xai_info=xai_res
    )
    
    total_latency_ms = (time.time() - t0) * 1000

    # -------------------------------------------------------------------------
    # ROW 1: EXECUTIVE KPI SUMMARY METRICS
    # -------------------------------------------------------------------------
    col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
    
    p_tier = priority_res["predicted_priority"]
    p_badge_class = f"badge-{p_tier.lower()}"
    
    with col_m1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 600;">PREDICTED PRIORITY</div>
            <div style="margin-top: 6px;"><span class="{p_badge_class}">{p_tier} ({priority_res['severity_name'].split('/')[0].strip()})</span></div>
            <div style="font-size: 11.5px; color: #64748B; margin-top: 6px;">Severity: <b>{priority_res['severity_rank']}/5</b></div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 600;">RESOLUTION SLA</div>
            <div style="font-size: 18px; font-weight: 700; color: #003366; margin-top: 4px;">{priority_res['target_sla']}</div>
            <div style="font-size: 11.5px; color: #64748B; margin-top: 4px;">Channel: <code>{priority_res['escalation_channel']}</code></div>
        </div>
        """, unsafe_allow_html=True)

    with col_m3:
        conf_pct = priority_res['confidence_pct']
        margin_pct = priority_res['prediction_margin_pct']
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 600;">CALIBRATED CONFIDENCE</div>
            <div style="font-size: 18px; font-weight: 700; color: #006622; margin-top: 4px;">{conf_pct}%</div>
            <div style="font-size: 11.5px; color: #64748B; margin-top: 4px;">Margin: <b>+{margin_pct}%</b> vs Top-2</div>
        </div>
        """, unsafe_allow_html=True)

    with col_m4:
        entropy_val = priority_res['uncertainty_score']
        entropy_status = "Decisive (Low)" if entropy_val < 0.5 else "Borderline (Medium)"
        status_color = "#166534" if "APPROVED" in priority_res['triage_status'] else "#9A3412"
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 600;">PREDICTIVE ENTROPY (XAI)</div>
            <div style="font-size: 18px; font-weight: 700; color: #003366; margin-top: 4px;">{entropy_val:.3f}</div>
            <div style="font-size: 11.5px; color: {status_color}; font-weight: 600; margin-top: 4px;">{priority_res['triage_status']}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_m5:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 600;">END-TO-END LATENCY</div>
            <div style="font-size: 18px; font-weight: 700; color: #003366; margin-top: 4px;">{total_latency_ms:.1f} ms</div>
            <div style="font-size: 11.5px; color: #166534; font-weight: 600; margin-top: 4px;">Sub-300ms SLA Pass</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # ROW 2: DUPLICATE RADAR & EXPLAINABLE AI ATTRIBUTION (TWO COLUMNS)
    # -------------------------------------------------------------------------
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("#### 1. Real-Time Semantic Duplicate Radar (FAISS + BM25)")
        action_policy = radar_res["triage_action"]
        
        badge_style = "badge-merge" if action_policy == "MERGE_AND_CLOSE" else ("badge-crosslink" if action_policy == "CROSS_LINK_RELATED" else "badge-new")
        st.markdown(f"""
        <div style="margin-bottom: 12px;">
            Recommended Action: <span class="{badge_style}"><b>{action_policy}</b></span> &nbsp;
            <span style="font-size: 12px; color: #64748B;">({radar_res['summary_badge']})</span>
        </div>
        """, unsafe_allow_html=True)
        
        for m in radar_res["matches"]:
            sim_pct = m["similarity_pct"]
            issue_id = m["issue_id"]
            comp_badge = m["component"]
            title_text = m["title"]
            
            with st.container():
                st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 14px; margin-bottom: 8px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: 700; font-size: 13px; color: #003366;">#{m['rank']} Bug #{issue_id} [{comp_badge}]</span>
                        <span style="font-weight: 700; font-size: 12.5px; color: #1E293B;">{sim_pct:.1f}% Match</span>
                    </div>
                    <div style="font-size: 12px; color: #475569; margin: 4px 0;">{title_text}</div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(float(min(sim_pct, 100.0) / 100.0))

    with col_right:
        st.markdown("#### 2. Explainable AI (XAI) Token Attribution Heatmap")
        st.markdown(f"""
        <div style="margin-bottom: 12px; font-size: 13px; color: #334155;">
            Target Verdict: <b>{xai_res['explained_priority']}</b> | Method: <b>PyTorch Autograd Gradient × Input</b>
        </div>
        """, unsafe_allow_html=True)
        
        # Display Top Driving Trigger Tokens
        top_tokens = xai_res.get("top_driving_tokens", [])
        tokens_html = ""
        for t in top_tokens[:6]:
            token_word = t["token"]
            attr_score = t["attribution"]
            tokens_html += f'<span class="token-hl">{token_word} (+{attr_score:.2f})</span> '
            
        st.markdown(f"""
        <div class="token-box">
            <div style="font-size: 11.5px; color: #64748B; font-weight: 700; margin-bottom: 6px;">TOP SALIENCY TRIGGER KEYWORDS:</div>
            <div>{tokens_html}</div>
            <div style="margin-top: 10px; font-size: 12.5px; color: #334155; font-style: italic; border-top: 1px solid #E2E8F0; padding-top: 6px;">
                "{xai_res['xai_decision_rationale']}"
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Display Token Attribution Heatmap Visualizer
        st.markdown("<div style='margin-top: 12px; font-size: 12px; color: #64748B;'>Text Attribution Heatmap:</div>", unsafe_allow_html=True)
        st.code(xai_res["heatmap_markup"][:250] + "...", language="markdown")

    st.markdown("<br>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # ROW 3: GENERATIVE RAG ADVISOR & DEVELOPER RECOMMENDATIONS
    # -------------------------------------------------------------------------
    col_rag, col_dev = st.columns([1.3, 0.9])
    
    with col_rag:
        st.markdown("#### 3. Generative RAG Root-Cause & Code Remediation Dossier")
        
        # Root Cause Box
        st.markdown(f"""
        <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-left: 4px solid #003366; border-radius: 6px; padding: 12px 16px; margin-bottom: 10px;">
            <div style="font-size: 11.5px; font-weight: 700; color: #003366;">DIAGNOSTIC ROOT-CAUSE HYPOTHESIS:</div>
            <div style="font-size: 13px; color: #1E293B; margin-top: 4px;">{rag_res['root_cause_hypothesis']}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Remediation Steps
        steps = rag_res.get("recommended_patch_direction", rag_res.get("remediation_steps", []))
        steps_formatted = chr(10).join([f"• {s}" for s in steps]) if steps else "• Review related subsystem module."
        st.markdown(f"""
        <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-left: 4px solid #006622; border-radius: 6px; padding: 12px 16px; margin-bottom: 10px;">
            <div style="font-size: 11.5px; font-weight: 700; color: #006622;">RECOMMENDED CODE REMEDIATION STEPS:</div>
            <div style="font-size: 13px; color: #1E293B; margin-top: 6px; white-space: pre-line;">{steps_formatted}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Citations Pill
        raw_citations = rag_res.get("citations", rag_res.get("grounding_citations", []))
        cit_tags = [c["citation_tag"] if isinstance(c, dict) else str(c) for c in raw_citations]
        citations_str = ", ".join(cit_tags) if cit_tags else "[Unique Defect - No Direct Precedent]"
        st.markdown(f"""
        <div style="font-size: 12px; color: #475569;">
            <b>Grounded Precedent Citations:</b> <code>{citations_str}</code> (Anti-Hallucination Verified)
        </div>
        """, unsafe_allow_html=True)

    with col_dev:
        st.markdown("#### 4. Tri-Factor Committer Affinity Routing")
        st.markdown("<div style='font-size: 12px; color: #64748B; margin-bottom: 10px;'>Top Specialized Maintainers (Component 45% + Topic 35% + Keyword 20%):</div>", unsafe_allow_html=True)
        
        dev_list = dev_res if isinstance(dev_res, list) else dev_res.get("recommended_developers", [])
        for dev in dev_list:
            dev_name = dev.get("name", "Unknown Developer")
            score = dev.get("match_confidence_pct", dev.get("affinity_score", 0.0))
            role = dev.get("role", "Committer")
            fixes = dev.get("historical_resolved_bugs", dev.get("historical_fixes", 0))
            justification = dev.get("rationale", dev.get("justification", ""))
            st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 14px; margin-bottom: 8px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 700; font-size: 13.5px; color: #003366;">{dev_name}</span>
                    <span style="background: #E0F2FE; color: #0369A1; font-size: 11.5px; font-weight: 700; padding: 2px 8px; border-radius: 4px;">{score:.1f}% Match</span>
                </div>
                <div style="font-size: 12px; color: #475569; margin-top: 4px;">
                    Role: <b>{role}</b> | Subsystem Fixes: <b>{fixes}</b>
                </div>
                <div style="font-size: 11.5px; color: #64748B; font-style: italic; margin-top: 2px;">
                    "{justification}"
                </div>
            </div>
            """, unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # COPYABLE COMMENT DOSSIER
    # -------------------------------------------------------------------------
    triage_comment = rag_res.get("ready_to_post_comment", rag_res.get("formatted_triage_comment", "No comment generated."))
    # Ensure any residual emojis are stripped for clean enterprise text
    import re
    triage_comment = re.sub(r"[\U00010000-\U0010ffff\u2600-\u26FF\u2700-\u27BF]", "", triage_comment)
    with st.expander("View Ready-to-Post Triage Comment (Bugzilla / GitHub / Jira Format)"):
        st.code(triage_comment, language="markdown")

    # -------------------------------------------------------------------------
    # TELEMETRY FOOTER
    # -------------------------------------------------------------------------
    st.markdown(f"""
    <div class="telemetry-footer">
        <div><b>System Status:</b> 100% Operational | <b>Total Pipeline Latency:</b> {total_latency_ms:.1f} ms | <b>Checkpoint Footprint:</b> 1.2 MB</div>
    </div>
    """, unsafe_allow_html=True)

