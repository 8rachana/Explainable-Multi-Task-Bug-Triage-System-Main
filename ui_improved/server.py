"""
FastAPI / HTTP API Server for React Bug Triage Dashboard
Bridges ui_improved React interface directly to Phase 2 models.
"""

import os
import sys
import time
from typing import Dict, Any
from http.server import HTTPServer, SimpleHTTPRequestHandler
import json

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

PORT = 8080

class TriageAPIHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Enable CORS for local React development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == "/api/triage":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            req = json.loads(post_data.decode('utf-8'))

            title = req.get("title", "")
            component = req.get("component", "Core")
            description = req.get("description", "")
            top_k = req.get("top_k", 3)

            # Lazy import Phase 2 modules when called
            try:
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

                query_text = f"{title}\nComponent: {component}\nDescription: {description}"
                t0 = time.time()

                priority_res = calibrator.calibrate_and_decide(query_text)
                radar_res = visualizer.scan_and_visualize(query_text, top_k=top_k)
                xai_res = explainer.explain(query_text, top_n_keywords=5)
                dev_res = dev_recommender.recommend(query_text, top_k=3)
                rag_res = rag_advisor.synthesize_triage_pack(query_text, priority_res, radar_res, dev_res, xai_res)

                elapsed_ms = (time.time() - t0) * 1000

                response = {
                    "status": "success",
                    "latency_ms": round(elapsed_ms, 2),
                    "priority": priority_res,
                    "radar": radar_res,
                    "xai": xai_res,
                    "developer": dev_res,
                    "rag": rag_res
                }
            except Exception as e:
                response = {
                    "status": "error",
                    "message": str(e)
                }

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            super().do_POST()

def run_server():
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, TriageAPIHandler)
    print(f"React Triage Backend API Server running at http://localhost:{PORT}")
    print("Serving static files and /api/triage endpoint.")
    httpd.serve_forever()

if __name__ == "__main__":
    run_server()
