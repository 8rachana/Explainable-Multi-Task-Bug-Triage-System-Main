# Interactive Autonomous Bug Triage Assistant UI (Light Theme)
## M.Tech Individual Project (Phase 2) — PES University
**Candidate:** Rachana R (`PES2PGE24DS285`) | **Guide:** Prof. Ramesh G

---

## Overview

This directory (`ui/`) contains the complete interactive, light-themed web dashboard for the **Explainable Multi-Task Bug Report Prioritization and Triage System**.

It connects directly to the 4-layer Phase 2 backend to demonstrate live triage in sub-second latency (**~259 ms**):
1. **Priority Decision & Calibrated SLAs** (P1 Blocker to P5 Trivial, Shannon Entropy Uncertainty)
2. **Real-Time Duplicate Radar Visualizer** (Meta FAISS Dense + BM25Okapi Sparse via RRF)
3. **Explainable AI (XAI) Token Attribution Heatmap** (PyTorch Autograd Gradient × Input Saliency)
4. **Generative RAG Root-Cause & Code Remediation Dossier** (Diagnostic hypothesis, 3 patch steps, citations `[Ref Bug #...]`)
5. **Tri-Factor Committer Affinity Routing** (Top-3 specialized maintainers)

---

## How to Launch the UI

Run the following command from the project root directory in PowerShell or CMD:

```powershell
.venv\Scripts\streamlit.exe run ui/app.py
```

Or using python:

```powershell
.venv\Scripts\python.exe -m streamlit run ui/app.py
```

The application will launch automatically at:
**`http://localhost:8501`**

---

## Features & Highlights

* **100% Offline & Local Execution:** Zero external cloud calls, no network dependencies, completely safe for viva presentations.
* **Instant One-Click Scenarios:** Includes 5 preset real-world bug scenarios (P1 Blocker JVM Deadlock, P2 Critical Debug Hang, P3 Normal CVS Sync Duplicate, P4 Minor UI Theme Reset, P5 Trivial Javadoc Typo).
* **Enterprise Light Theme:** Crisp `#FFFFFF` card layout, clean typography, `#003366` primary styling, and color-coded priority and action badges.
* **Copyable Bugzilla / Jira Comment:** 1-click export of the complete technical dossier ready to post into issue tracking systems.

