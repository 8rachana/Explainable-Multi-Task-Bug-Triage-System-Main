"""
Live Local Demo Server for Online Workspace Portal (v1 -> v2 Same URL) + Real Phase 2 AI Triage Engine.
Does NOT modify any existing project files; operates strictly inside demo_portal/ and imports Phase2/ read-only.

Routes:
  GET  /portal                 -> Serves active release (portal_v1.html or portal_v2.html) on the EXACT SAME URL
  GET  /triage  (or /)         -> Serves demo_portal/triage_cockpit.html (live-connected triage dashboard)
  GET  /api/status             -> Current deployment version, engine status, and recorded portal bugs
  POST /api/deploy             -> Switch deployment version (v1 / v2) or reset session bug store
  POST /api/submit_portal_bug  -> Submit bug from /portal, run REAL Phase2/ AI pipeline, store for v1->v2 duplicate tracking
  POST /api/triage             -> Run REAL Phase2/ AI pipeline on any custom or live-fetched bug report
  POST /api/fetch_url          -> Fetch live GitHub Issue or public webpage URL for real-time external testing
"""

import os
import sys

# Load locally cached HuggingFace / SentenceTransformer models immediately without waiting on network
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import re
import json
import time
import datetime
import threading
import urllib.request
import urllib.error
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORTAL_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(PORTAL_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Ensure relative paths inside Phase2/ (like Phase2\models\...) resolve cleanly
os.chdir(PROJECT_ROOT)

STATE_FILE = os.path.join(PORTAL_DIR, "deployment_state.json")
BUGS_FILE = os.path.join(PORTAL_DIR, "portal_bugs_store.json")
PORT = 8080


def read_deploy_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data.get("version") in ("v1", "v2"):
                    return data
        except Exception:
            pass
    state = {
        "version": "v1",
        "deployed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_url": f"http://localhost:{PORT}/portal"
    }
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return state


def write_deploy_state(version: str):
    state = {
        "version": version,
        "deployed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_url": f"http://localhost:{PORT}/portal"
    }
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return state


def read_portal_bugs():
    if os.path.exists(BUGS_FILE):
        try:
            with open(BUGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    return []


def write_portal_bugs(bugs):
    with open(BUGS_FILE, "w", encoding="utf-8") as f:
        json.dump(bugs, f, indent=2)


class RealPhase2TriageEngine:
    """Singleton wrapper loading all real Phase 2 neural & retrieval modules once at startup."""

    def __init__(self):
        self.lock = threading.Lock()
        self.ready = False
        self.load_time_s = 0.0
        self.topic_router = None
        self.calibrator = None
        self.visualizer = None
        self.explainer = None
        self.dev_recommender = None
        self.rag_advisor = None
        self._initialize()

    def _initialize(self):
        t0 = time.time()
        print("=" * 78)
        print("  INITIALIZING REAL PHASE 2 MULTI-TASK AI PIPELINE (ONE-TIME STARTUP LOAD)")
        print("=" * 78)

        from Phase2.layer4_priority_decision import PriorityDecisionCalibrator
        from Phase2.layer4_duplicate_visualizer import DuplicateRadarVisualizer
        from Phase2.layer4_xai_explainer import PriorityXAIExplainer
        from Phase2.layer3_developer_recommender import DeveloperAssignmentRecommender
        from Phase2.layer4_rag_advisor import GenerativeRAGPatchAdvisor

        # Optional LDA Topic Router (Stream A)
        try:
            from Phase2.layer2_dual_stream import StreamATopicRouter
            lda_path = os.path.join(PROJECT_ROOT, "Base_Main", "extracted", "lda.pkl")
            vec_path = os.path.join(PROJECT_ROOT, "Base_Main", "extracted", "vec.pkl")
            if os.path.exists(lda_path) and os.path.exists(vec_path):
                self.topic_router = StreamATopicRouter(lda_path, vec_path)
                print("[Engine] Layer 2 Stream A: LDA Topic Router (k=10) loaded.")
        except Exception as e:
            print(f"[Engine] Note: LDA Topic Router skipped ({e}); keyword/subsystem routing active.")

        self.calibrator = PriorityDecisionCalibrator()
        self.visualizer = DuplicateRadarVisualizer()
        self.explainer = PriorityXAIExplainer(classifier=self.calibrator.classifier)
        self.dev_recommender = DeveloperAssignmentRecommender()
        self.rag_advisor = GenerativeRAGPatchAdvisor()

        self.load_time_s = round(time.time() - t0, 2)
        self.ready = True
        print(f"[Engine] All Phase 2 AI models ready in {self.load_time_s}s!")
        print("=" * 78)

    def run_triage(self, title: str, component: str, description: str, top_k: int = 3,
                   release: str = "live", register_in_portal_store: bool = False,
                   source_url: str = ""):
        query_text = f"{title}\nComponent: {component}\nDescription: {description}"

        with self.lock:
            t0 = time.time()

            # 1. Layer 2 Stream A: LDA Topic Routing (if loaded)
            topic_info = {"topic_id": None, "topic_name": f"{component} Subsystem", "confidence": 0.85}
            if self.topic_router is not None:
                try:
                    topic_info = self.topic_router.route_topic(f"{title} {description}")
                except Exception:
                    pass

            # 2. Layer 3.1 + 4.1: LoRA Priority Classifier + Calibration + Entropy + SLA
            priority_res = self.calibrator.calibrate_and_decide(query_text)

            # 3. Layer 2 Stream B + 3.2 + 4.2: Hybrid FAISS/BM25 + Siamese SBERT Duplicate Detection
            # 3a. Check against 10,000 historical Eclipse bugs
            hist_radar = self.visualizer.scan_and_visualize(query_text, top_k=top_k)

            # 3b. Check against live session Portal bugs (v1/v2) using the SAME real Siamese SBERT model
            def _infer_screen(t_str: str, c_str: str) -> str:
                tl = (t_str or "").lower()
                if "auto-sync" in tl or "background" in tl:
                    return "Workspace Tools (Background Auto-Sync)"
                if "pdf" in tl or "export" in tl or "outofmemory" in tl:
                    return "Workspace Tools (PDF Export)"
                if "classloader" in tl or "corba" in tl or "ejb" in tl:
                    return "App Server Plug-in Connector"
                if "toolbar" in tl or "tooltip" in tl or "preferences" in tl:
                    return "Workspace Preferences (Display Settings)"
                if "sync" in tl:
                    return "Workspace Project Files (Sync)"
                return f"{c_str or 'Core'} Screen"

            def _age_days(ts_str: str) -> int:
                try:
                    dt = datetime.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
                    return max(0, (datetime.datetime.now() - dt).days)
                except Exception:
                    return 0

            existing_portal_bugs = read_portal_bugs()
            portal_candidates = []
            for pb in existing_portal_bugs:
                rel = pb.get("release", "v1.0")
                sub_at = pb.get("submitted_at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                portal_candidates.append({
                    "issue_id": pb["issue_id"],
                    "title": pb["title"],
                    "description": pb["description"],
                    "component": pb["component"],
                    "priority": pb["priority"],
                    "release": rel,
                    "sprint": pb.get("sprint") or ("Sprint 25 (v2.0)" if rel == "v2.0" else "Sprint 24 (v1.0)"),
                    "screen": pb.get("screen") or _infer_screen(pb["title"], pb["component"]),
                    "reporter": pb.get("reporter") or "QA Engineer (CloudSync Portal)",
                    "submitted_at": sub_at,
                    "age_days": _age_days(sub_at),
                    "source": "portal_live"
                })

            formatted_portal_matches = []
            if portal_candidates:
                verified_portal = self.visualizer.siamese.verify_candidates(query_text, portal_candidates)
                for cand in verified_portal:
                    sim = cand.get("siamese_similarity", 0.0)
                    sim_pct = cand.get("siamese_similarity_pct", sim * 100.0)
                    badge, verdict, action = self.visualizer.classify_match(sim)
                    formatted_portal_matches.append({
                        "rank": 0,
                        "issue_id": cand["issue_id"],
                        "title": cand["title"],
                        "description": cand["description"],
                        "component": cand["component"],
                        "priority": cand["priority"],
                        "release": cand.get("release", "v1.0"),
                        "sprint": cand.get("sprint", "Sprint 24 (v1.0)"),
                        "screen": cand.get("screen", "CloudSync Workspace"),
                        "reporter": cand.get("reporter", "QA Engineer (CloudSync Portal)"),
                        "submitted_at": cand.get("submitted_at", ""),
                        "age_days": cand.get("age_days", 0),
                        "source": "portal_live",
                        "similarity_score": round(sim, 4),
                        "similarity_pct": round(sim_pct, 1),
                        "visual_bar": self.visualizer.render_progress_bar(sim_pct),
                        "badge": badge,
                        "verdict": verdict,
                        "recommended_action": action,
                        "hybrid_rrf_score": round(sim, 4),
                        "dense_rank": "Live Portal",
                        "bm25_rank": "Live Portal"
                    })

            # Combine historical matches + live portal matches, sorted by real Siamese similarity descending
            combined_matches = []
            for hm in hist_radar.get("matches", []):
                hm_copy = dict(hm)
                hm_copy["source"] = "historical_eclipse"
                hm_copy["sprint"] = "Archived Release"
                hm_copy["screen"] = f"{hm_copy.get('component', 'Platform')} Subsystem"
                hm_copy["reporter"] = "Eclipse Community Archive"
                hm_copy["submitted_at"] = "Archived (2001–2013)"
                hm_copy["age_days"] = 4500
                combined_matches.append(hm_copy)
            combined_matches.extend(formatted_portal_matches)
            combined_matches.sort(key=lambda x: x.get("similarity_score", 0.0), reverse=True)

            # Assign ranks across all combined matches (preserving both portal + archive pools for instant Sprint filtering)
            for idx, m in enumerate(combined_matches, 1):
                m["rank"] = idx
            top_matches = combined_matches[:max(top_k, 3)]

            highest_sim = top_matches[0]["similarity_score"] if top_matches else 0.0
            has_confirmed_dup = any(m["verdict"] == "DUPLICATE_FOUND" for m in top_matches)
            primary_parent_id = next((m["issue_id"] for m in top_matches if m["verdict"] == "DUPLICATE_FOUND"), None)
            primary_parent_source = next((m.get("source") for m in top_matches if m["verdict"] == "DUPLICATE_FOUND"), None)

            if has_confirmed_dup:
                triage_action = "MERGE_AND_CLOSE"
                summary_badge = "[CONFIRMED DUPLICATE DETECTED]"
            elif highest_sim >= self.visualizer.related_threshold:
                triage_action = "CROSS_LINK_RELATED"
                summary_badge = "[RELATED DEFECTS IDENTIFIED]"
            else:
                triage_action = "TRIAGE_AS_NEW"
                summary_badge = "[UNIQUE DEFECT - NO DUPLICATES]"

            radar_res = {
                "query_snippet": query_text.strip().replace("\n", " ")[:120] + "...",
                "triage_action": triage_action,
                "summary_badge": summary_badge,
                "has_confirmed_duplicate": has_confirmed_dup,
                "primary_parent_issue_id": primary_parent_id,
                "primary_parent_source": primary_parent_source,
                "highest_similarity_pct": round(highest_sim * 100.0, 1),
                "match_count": len(top_matches),
                "matches": top_matches,
                "all_matches": combined_matches[:10],
                "portal_bug_pool_size": len(existing_portal_bugs),
                "historical_index_size": int(self.visualizer.radar.faiss_index.ntotal),
                "latency_ms": hist_radar.get("latency_ms", 0.0)
            }

            # 4. Layer 4.3: PyTorch Autograd Gradient x Input XAI Saliency
            xai_res = self.explainer.explain(
                query_text,
                target_priority=priority_res["predicted_priority"],
                top_n_keywords=6
            )

            # 5. Layer 3.3: Tri-Factor Developer Assignment Recommender
            dev_res = self.dev_recommender.recommend(
                title=title,
                component=component,
                description=description,
                topic_id=topic_info.get("topic_id"),
                top_k=3
            )

            # 6. Layer 4.4: Grounded RAG Root-Cause & Patch Advisor
            rag_res = self.rag_advisor.synthesize_triage_pack(
                query_text=query_text,
                priority_info=priority_res,
                radar_info=radar_res,
                developer_info=dev_res,
                xai_info=xai_res
            )

            elapsed_ms = round((time.time() - t0) * 1000.0, 2)

            result_payload = {
                "status": "success",
                "engine": "REAL_PHASE2_NEURAL_PIPELINE",
                "latency_ms": elapsed_ms,
                "release": release,
                "source_url": source_url,
                "input": {
                    "title": title,
                    "component": component,
                    "description": description
                },
                "topic": topic_info,
                "priority": priority_res,
                "radar": radar_res,
                "xai": xai_res,
                "developer": dev_res,
                "rag": rag_res
            }

            if register_in_portal_store:
                new_id = f"PORTAL-{len(existing_portal_bugs) + 1}"
                result_payload["portal_bug_id"] = new_id
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                record = {
                    "issue_id": new_id,
                    "release": release,
                    "sprint": "Sprint 25 (v2.0)" if release == "v2.0" else "Sprint 24 (v1.0)",
                    "screen": _infer_screen(title, component),
                    "reporter": "QA Engineer (CloudSync Portal)",
                    "source_url": source_url or f"http://localhost:{PORT}/portal",
                    "submitted_at": now_str,
                    "title": title,
                    "component": component,
                    "description": description,
                    "priority": priority_res["predicted_priority"],
                    "is_duplicate": has_confirmed_dup,
                    "parent_id": primary_parent_id,
                    "highest_similarity_pct": radar_res["highest_similarity_pct"],
                    "triage_result": result_payload
                }
                existing_portal_bugs.append(record)
                write_portal_bugs(existing_portal_bugs)

            return result_payload


def fetch_external_url(target_url: str):
    """Fetches a live GitHub Issue via GitHub API or extracts text from a public URL."""
    target_url = target_url.strip()
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    # Check if GitHub issue URL: https://github.com/owner/repo/issues/123
    gh_match = re.match(r"https?://github\.com/([^/]+)/([^/]+)/issues/(\d+)", target_url)
    if gh_match:
        owner, repo, issue_num = gh_match.groups()
        api_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_num}"
        req = urllib.request.Request(
            api_url,
            headers={"User-Agent": "Explainable-Bug-Triage-Demo/1.0", "Accept": "application/vnd.github.v3+json"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            issue = json.loads(resp.read().decode("utf-8"))
        title = issue.get("title", f"GitHub Issue #{issue_num}")
        body = (issue.get("body") or "No description provided.")[:1800]
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        comp = "UI" if "ui" in repo.lower() else ("Core Runtime" if "core" in repo.lower() else "Core Runtime")
        if labels:
            body = f"[Labels: {', '.join(labels)}]\n" + body
        return {
            "status": "success",
            "source_type": "github_issue",
            "source_url": target_url,
            "title": title,
            "component": comp,
            "description": body
        }

    # Generic webpage URL fallback
    req = urllib.request.Request(target_url, headers={"User-Agent": "Mozilla/5.0 (Explainable-Bug-Triage-Demo)"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    page_title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else target_url
    clean_html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.IGNORECASE | re.DOTALL)
    clean_text = re.sub(r"<[^>]+>", " ", clean_html)
    clean_text = re.sub(r"\s+", " ", clean_text).strip()[:1400]
    return {
        "status": "success",
        "source_type": "web_page",
        "source_url": target_url,
        "title": f"Live URL Report: {page_title[:100]}",
        "component": "Core Runtime",
        "description": clean_text or f"Fetched live content from {target_url}"
    }


ENGINE = None


class DemoPortalHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {self.command} {self.path}")

    def _send_json(self, obj, code=200):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html_file(self, filepath):
        if not os.path.exists(filepath):
            self.send_error(404, f"File not found: {filepath}")
            return
        with open(filepath, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")

        if path == "/portal":
            state = read_deploy_state()
            ver = state.get("version", "v1")
            html_file = os.path.join(PORTAL_DIR, "portal_v2.html" if ver == "v2" else "portal_v1.html")
            self._send_html_file(html_file)
            return

        if path in ("", "/unified"):
            self._send_html_file(os.path.join(PORTAL_DIR, "unified.html"))
            return

        if path in ("/triage", "/demo_portal/triage_cockpit.html"):
            self._send_html_file(os.path.join(PORTAL_DIR, "triage_cockpit.html"))
            return

        if path == "/api/status":
            state = read_deploy_state()
            bugs = read_portal_bugs()
            # Return concise summaries + full triage lookup if requested via ?bug_id=
            qs = parse_qs(parsed.query)
            bug_id = qs.get("bug_id", [None])[0]
            selected_bug = next((b for b in bugs if b["issue_id"] == bug_id), None) if bug_id else None
            summaries = [{k: v for k, v in b.items() if k != "triage_result"} for b in bugs]
            self._send_json({
                "status": "ok",
                "engine_ready": bool(ENGINE and ENGINE.ready),
                "engine_load_time_s": ENGINE.load_time_s if ENGINE else 0,
                "deployment": state,
                "portal_bugs": summaries,
                "selected_bug": selected_bug
            })
            return

        if path.startswith("/api/portal_bug/"):
            bug_id = path.split("/api/portal_bug/", 1)[1]
            bugs = read_portal_bugs()
            found = next((b for b in bugs if b["issue_id"] == bug_id), None)
            if found:
                self._send_json({"status": "success", "bug": found})
            else:
                self._send_json({"status": "error", "message": f"Bug {bug_id} not found"}, code=404)
            return

        self.send_error(404, "Endpoint not found. Use /portal or /triage")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        content_len = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_len) if content_len > 0 else b"{}"
        try:
            req = json.loads(raw_body.decode("utf-8"))
        except Exception:
            req = {}

        if path == "/api/deploy":
            if req.get("reset_bugs"):
                write_portal_bugs([])
            version = req.get("version")
            if version in ("v1", "v2"):
                state = write_deploy_state(version)
            else:
                state = read_deploy_state()
            self._send_json({
                "status": "success",
                "deployment": state,
                "portal_bugs_count": len(read_portal_bugs())
            })
            return

        if path in ("/api/submit_portal_bug", "/api/triage"):
            title = (req.get("title") or "").strip()
            component = (req.get("component") or "Core Runtime").strip()
            description = (req.get("description") or "").strip()
            top_k = int(req.get("top_k") or 3)
            release = req.get("release") or read_deploy_state().get("version", "v1")
            source_url = req.get("source_url") or ""
            register = (path == "/api/submit_portal_bug") or bool(req.get("register_in_store", False))

            if not title and not description:
                self._send_json({"status": "error", "message": "Please provide a bug title or description."}, code=400)
                return

            try:
                res = ENGINE.run_triage(
                    title=title,
                    component=component,
                    description=description,
                    top_k=top_k,
                    release=release,
                    register_in_portal_store=register,
                    source_url=source_url
                )
                self._send_json(res)
            except Exception as e:
                import traceback
                traceback.print_exc()
                self._send_json({"status": "error", "message": str(e)}, code=500)
            return

        if path == "/api/fetch_url":
            url = (req.get("url") or "").strip()
            if not url:
                self._send_json({"status": "error", "message": "Please enter a valid URL."}, code=400)
                return
            try:
                fetched = fetch_external_url(url)
                self._send_json(fetched)
            except Exception as e:
                self._send_json({"status": "error", "message": f"Failed to fetch URL: {e}"}, code=502)
            return

        self.send_error(404, "Unknown POST endpoint")


def run_server():
    global ENGINE
    read_deploy_state()
    ENGINE = RealPhase2TriageEngine()
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), DemoPortalHandler)
    print("\n" + "*" * 78)
    print("  LIVE DEMO SERVER READY!")
    print(f"  1. Dummy Workspace Portal (Same URL v1/v2) : http://localhost:{PORT}/portal")
    print(f"  2. Live AI Bug Triage Dashboard            : http://localhost:{PORT}/triage")
    print(f"  3. Redeploy CLI Command                    : python demo_portal/deploy.py v2")
    print("*" * 78 + "\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down demo server cleanly...")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
