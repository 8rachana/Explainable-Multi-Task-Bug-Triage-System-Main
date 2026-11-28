# Autonomous Bug Triage Cockpit (React Enterprise Edition)
**Folder:** `ui_improved/`  
**Candidate:** Rachana R (SRN: `PES2PGE24DS285`) | **Guide:** Prof. Ramesh G  
**Institution:** PES University | M.Tech Data Science & AI (Phase 2 Review 2)

---

## 🌟 Overview & Key Features

This folder contains the complete, modern **React 18** enterprise dashboard developed in direct response to **Prof. Ramesh G's** guidance for Review 2.

### What Was Asked & Implemented:

1. **Full React Architecture (Light Theme):**
   - Clean, professional executive palette (`#F8FAFC` page background, `#003366` navy primary, `#0F4C81` steel blue, and high-contrast typography).
   - Component-driven architecture with reactive state management (`useState`, `useEffect`).

2. **Two-Way Bug Tracker Connectivity (Jira / Bugzilla / GitHub Integration):**
   - **Clickable Eclipse Bugzilla Links:** Every candidate in the Duplicate Radar has a live link button (`[Open on Bugzilla ↗]`) that connects directly to the real public ticket on `bugs.eclipse.org` (e.g., Bug #9704, #13584, #10268).
   - **One-Click Jira Incident Dispatch Modal:** An interactive `[🚀 Dispatch to Jira / Webhook]` action that simulates automated ticket creation (`#JIRA-2026-9812`) and notification to the `#critical-incident-war-room`.
   - **Tab 3: Issue Tracker Integrations:** Dedicated dashboard view showcasing connectors for Eclipse Bugzilla, Atlassian Jira, and GitHub Issues.

3. **Dedicated "AI Agents & Model Health Telemetry" Tab (Prof. Ramesh's Direct Request):**
   - **Tab 2: AI Agents & Model Health:** Displays the 5 background models powering the system:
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

## 🔒 File Safety & Non-Interference Guarantee
All new React code lives strictly inside `ui_improved/`.  
**Zero existing files outside this folder were touched or altered.**
