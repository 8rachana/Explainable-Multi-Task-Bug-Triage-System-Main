# Explainable Multi-Task Bug Report Prioritization and Triage System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-EE4C2C.svg)](https://pytorch.org/)
[![HuggingFace LoRA](https://img.shields.io/badge/PEFT-LoRA%20(1.2MB)-FFD21E.svg)](https://huggingface.co/)
[![Meta FAISS](https://img.shields.io/badge/Meta%20FAISS-Dense%20Radar-008080.svg)](https://github.com/facebookresearch/faiss)
[![License](https://img.shields.io/badge/License-Academic%20Research-green.svg)]()

> **M.Tech in Data Science & Artificial Intelligence (Semester 4 Individual Capstone Project)**  
> **Institution:** Department of Computer Science & Engineering, PES University  
> **Student:** Rachana R (SRN: `PES2PGE24DS285`)  
> **Project Guide:** Prof. Ramesh G  

---

## 📌 Executive Summary

In large-scale open-source ecosystems (e.g., Eclipse, Mozilla, Apache), development teams receive hundreds of defect submissions daily. Manual bug triage—assigning priority (P1 Blocker to P5 Trivial), identifying duplicate reports, routing to specialized committers, and analyzing root causes—is labor-intensive, subjective, and accounts for up to **45% of total software maintenance costs**.

This project establishes an **autonomous, explainable 4-layer multi-task bug triage pipeline** that operates in **under 260 milliseconds on local hardware**, addressing the critical limitations of prior state-of-the-art literature:

1. **Severe Majority-Class Collapse Resolved:** Replaces cross-entropy loss with **Multi-Class Focal Loss ($\gamma = 2.0$)**, overcoming the 87.9% `P3` majority class imbalance and ensuring accurate detection of rare, critical `P1` Blocker bugs.
2. **360× Storage Footprint Reduction:** Implements Parameter-Efficient Fine-Tuning (**LoRA**, rank $r=8$, $\alpha=16$) on a BERT transformer backbone, training only **0.272% of parameters (298k weights)** and compressing checkpoint size from **440 MB down to 1.2 MB**.
3. **Sub-105ms Duplicate Radar:** Combines Meta FAISS dense semantic embeddings (384-d, 10,000 vectors) with sparse BM25Okapi lexical retrieval using **Reciprocal Rank Fusion (RRF)**.
4. **Transparent Explainable AI (XAI):** Employs PyTorch Autograd **Gradient $\times$ Input Token Saliency** to expose positive trigger keywords (e.g., `deadlock`, `nullpointerexception`) with human-readable rationale.
5. **Closed-Loop DevOps Dispatch:** Generates structured REST Webhook payloads (`POST /rest/api/2/issue`) for automated ticket creation in Jira and GitHub within SLA.

---

## 🏗️ 4-Layer System Architecture

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Layer 1: Ingestion & Text Preprocessing (Noise Scrubbing, Chronological 80/20 Split)   │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Layer 2: Dual-Stream Retrieval & Feature Extraction                                    │
│   ├─ Stream A: Unsupervised LDA Topic Router (k=10) & 8k Context Capacity Monitor     │
│   └─ Stream B: Hybrid Retrieval Radar (Meta FAISS Dense + BM25Okapi Sparse via RRF)    │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Layer 3: Multi-Task Neural Backbone & Efficient Training                               │
│   ├─ Sub-Module 3.1: Cost-Sensitive Priority Classifier (LoRA r=8, Focal Loss γ=2.0)   │
│   ├─ Sub-Module 3.2: Siamese Sentence-BERT Duplicate Bug Detector (Shared Metric)      │
│   └─ Sub-Module 3.3: Developer Assignment Recommender (Tri-Factor Committer Affinity)  │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Layer 4: Multi-Output Decision & Explainability (XAI)                                  │
│   ├─ Sub-Module 4.1: Priority Decision & Confidence Calibrator (Softmax T=1.05, SLAs)  │
│   ├─ Sub-Module 4.2: Duplicate Radar Visualizer (Merge / Cross-Link / New Badges)      │
│   ├─ Sub-Module 4.3: Explainable AI Token Attribution Heatmap (Gradient x Input)       │
│   └─ Sub-Module 4.4: Generative RAG Root-Cause & Patch Advisor (Historical Citations)  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## ⚡ Latency & Efficiency Benchmarks

| Pipeline Stage | Module / Component | Latency | Enterprise SLA Status |
|---|---|---|---|
| **Layer 1** | Ingestion & Diagnostic Preprocessing | ~15.00 ms | `< 50 ms` (Pass) |
| **Layer 2** | LDA Subsystem Routing & 8k Context Window | ~12.50 ms | `< 30 ms` (Pass) |
| **Layer 2** | Meta FAISS + BM25 Hybrid Retrieval Radar | ~102.81 ms | `< 150 ms` (Pass) |
| **Layer 3** | Sub-Mod 3.1: LoRA Priority Classifier (P1–P5) | ~29.60 ms | `< 50 ms` (Pass) |
| **Layer 3** | Sub-Mod 3.2: Siamese Duplicate Detector | ~16.20 ms | `< 30 ms` (Pass) |
| **Layer 3** | Sub-Mod 3.3: Tri-Factor Committer Affinity | ~1.85 ms | `< 10 ms` (Pass) |
| **Layer 4** | Sub-Mod 4.1: Temperature Softmax & SLAs | ~0.50 ms | `< 5 ms` (Pass) |
| **Layer 4** | Sub-Mod 4.2: Duplicate Policy Formulator | ~0.25 ms | `< 5 ms` (Pass) |
| **Layer 4** | Sub-Mod 4.3: PyTorch Autograd Saliency (XAI) | ~35.00 ms | `< 50 ms` (Pass) |
| **Layer 4** | Sub-Mod 4.4: Generative RAG Patch Advisor | ~3.00 ms | `< 10 ms` (Pass) |
| **TOTAL** | **Full End-to-End Autonomous Pipeline** | **259.72 ms** | **`< 500 ms` Real-Time SLA Pass** |

---

## 📁 Repository Structure

```text
├── Phase2/                         # Complete 4-Layer Autonomous Neural Engine
│   ├── layer2_dual_stream.py       # LDA Topic Routing & Hybrid FAISS + BM25 Radar
│   ├── layer3_priority_classifier.py# LoRA DistilBERT + Focal Loss Classifier
│   ├── layer3_siamese_detector.py  # Siamese S-BERT Metric Duplicate Detector
│   ├── layer3_developer_recommender.py # Tri-Factor Committer Affinity Model
│   ├── layer4_priority_decision.py # Temperature Softmax & SLA Policy Formulator
│   ├── layer4_duplicate_visualizer.py # Duplicate Radar Policy Engine
│   ├── layer4_xai_explainer.py     # Autograd Gradient x Input Saliency Heatmap
│   ├── layer4_rag_advisor.py       # Citation-Grounded Patch Remediation Advisor
│   ├── test_layer4_demo.py         # Master End-to-End Pipeline Verification Demo
│   └── models/
│       ├── lora_priority_adapters/ # Trained LoRA Adapter Weights (1.15 MB)
│       └── radar_index/            # Pre-Built FAISS & BM25 Indices (10,000 bugs)
├── ui_improved/                    # Enterprise React Triage Dashboard
│   ├── index.html                  # Standalone Light-Theme Dashboard with Live GitHub Testing
│   └── src/App.jsx                 # Full React Enterprise Cockpit Source
├── Base_Main/                      # Phase 1 Scientific Baseline Replication
│   ├── InitialProcessing/          # Dataset Preprocessing Notebooks
│   ├── Pipelines/                  # Baseline Model Pipelines
│   └── TopicModeling/              # Subsystem LDA Notebooks
├── Guidance2_explaination.md       # Comprehensive Technical & Mathematical Reference
├── Phase 2 review 2.pptx           # Final M.Tech Presentation Slide Deck
├── show_benchmark_results.py       # Automated Baseline vs Phase 2 Metric Comparator
├── predict_live_bug.py             # Live Bug Report CLI Prediction Utility
├── show_all_outputs.py             # Full Multi-Output Display Tool
└── requirements.txt                # Python Dependencies Specification
```

---

## 🚀 Quickstart & Verification Guide

### 1. Environment Setup
```bash
# Clone the repository
git clone https://github.com/8rachana/Explainable-Multi-Task-Bug-Triage-System-Main.git
cd Explainable-Multi-Task-Bug-Triage-System-Main

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate       # On Windows: .venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

### 2. Run the Master 4-Layer Multi-Task Pipeline Demo
Executes end-to-end inference across sample production incidents:
```bash
python -m Phase2.test_layer4_demo
```

### 3. Verify Baseline vs. Phase 2 Benchmark Metrics
Compares per-class F1, Macro-F1, Precision, and Recall against the 2025 base paper across 17,032 test bugs:
```bash
python show_benchmark_results.py
```

### 4. Run Single-Bug Live Prediction
```bash
python predict_live_bug.py
```

### 5. Launch the Interactive Web Dashboard
Open `ui_improved/index.html` directly in any web browser (Chrome, Edge, Firefox, Safari).  
* Features interactive scenario selection (Benchmark Bugzilla and Live Eclipse GitHub issues).
* Real-time duplicate radar, autograd saliency keywords, and automated Jira/GitHub dispatch simulation.

---

## 🔬 Scientific Citation & Academic Reference

* **Base Benchmark Paper:**  
  Riley Pierson & Armin Moin. *"Automated Bug Report Prioritization in Large Open-Source Projects"*, arXiv:2504.15912 [cs.SE], April 2025.
* **Dataset:** 85,156 bug reports from the Eclipse Foundation Bugzilla repository (2001–2020). Live testing conducted against `eclipse-platform/eclipse.platform.ui`.
