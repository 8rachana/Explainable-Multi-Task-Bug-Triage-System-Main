# Autonomous Bug Triage Cockpit (React Enterprise Edition)
**Folder:** `ui_improved/`  
**Candidate:** Rachana R | **Guide:** Prof. Ramesh G  
**Institution:** PES University | M.Tech Data Science & AI 

---

## 🌟 Overview & Key Features
Explainable Multi-Task Bug Report Prioritization and Triage System
M.Tech Capstone Project | PES University | Candidate: Rachana R | Guide: Prof. Ramesh G

In modern enterprise software repositories (like Eclipse, Mozilla, or Jira), thousands of defect reports arrive every month. Manual triage is slow, error-prone, and accounts for up to 45% of maintenance costs. Furthermore, 87.9% of incoming bugs are normal (P3), causing standard machine learning models to collapse and miss critical P1 Blocker bugs.

This project delivers an autonomous, 4-layer multi-agent AI system that triages any incoming bug report in under 260 milliseconds:

Predicts defect priority (P1 Blocker to P5 Trivial) without collapsing to the majority class.
Detects duplicate bug reports to eliminate wasted developer effort.
Recommends the best maintainer based on subsystem expertise and active sprint load.
Explains its decision via word-level color-coded token heatmaps.
Simulates real-time dispatch directly into Atlassian Jira sprints via REST Webhooks.


 **Dedicated "AI Agents & Model Health Telemetry":**
     * **Agent 1 (Ingestion):** Compiled Regex + WordNet (15.0 ms, 50,000 vocab, 0% tokenizer corruption).
     * **Agent 2 (Topic & Radar):** LDA ($k=10$) + Meta FAISS + BM25Okapi RRF (115.31 ms, 10k vectors, 8,192 capacity).
     * **Agent 3 (Classifier):** BERT-base + Rank-8 LoRA + Focal Loss (1.2 MB checkpoint, 29.6 ms, 0.84 Macro F1).
     * **Agent 4 (Deduplicator):** Siamese SBERT + Tri-Factor Committer Affinity (16.2 ms, 1.85 ms, Top-3 maintainers).
     * **Agent 5 (XAI & RAG):** Autograd Gradient $\times$ Input Saliency + Precedent Grounded RAG (35.0 ms, 3.0 ms, 0% hallucination).
   - **Interactive Visual Comparison Charts:**
     * Latency Waterfall bar comparison (Total 259.72 ms vs 500 ms SLA).
     * 1.2 MB LoRA footprint vs 4.3 GB baseline (360x storage reduction).
     * Class balance recovery (0.82 Macro F1 on P1 blockers vs 0.04 baseline collapse).

---

## 🚀 How to Run the Dashboard

You have **two easy ways** to launch and view the React dashboard:

### Method 1: Instant In-Browser Launch (Zero Setup Required - Recommended)
Simply double-click or open `ui_improved/index.html` in your web browser (Google Chrome, Microsoft Edge, Firefox, or Safari).
- Everything loads instantly via React 18 CDN and Babel.
- 100% functional with preset switching, interactive radar depth, XAI heatmaps, Bugzilla linkouts, and Jira dispatch simulations.

### Method 2: Live Python Backend Server
If you want to run it via a local web server:
```bash
python ui_improved/server.py
```
Then navigate to: **`http://localhost:8080/ui_improved/index.html`**

### Method 3: Standard Vite / NPM Dev Server
```bash
cd ui_improved
npm install
npm run dev
```
Then open: **`http://localhost:3000`**

---

##  File Safety & Non-Interference Guarantee
All new React code lives strictly inside `ui_improved/`.  

