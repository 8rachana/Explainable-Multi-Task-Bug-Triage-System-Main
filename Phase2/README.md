# Phase 2: Explainable Multi-Task Bug Report Prioritization and Triage System

This module implements the complete 4-layer production-grade architecture for the *Explainable Multi-Task Bug Report Prioritization and Triage System* (M.Tech Individual Project, PES University).

---

## Architecture Overview

```
Layer 1: Multi-Source Ingestion & Preprocessing (Text Extraction, Noise Scrubbing, 85k Bug Corpus)
                                      │
                                      ▼
Layer 2: Dual-Stream Retrieval & Feature Extraction
  ├─ Stream A: Unsupervised LDA Topic Router (k=10) & 8k Context Window Tracker
  └─ Stream B: Hybrid Retrieval Radar (Meta FAISS Dense + BM25Okapi Sparse via RRF)
                                      │
                                      ▼
Layer 3: Multi-Task Neural Backbone & Efficient Training
  ├─ Sub-Module 1: Cost-Sensitive Priority Classifier (LoRA r=8, Focal Loss γ=2.0, 1.2 MB weights)
  ├─ Sub-Module 2: Siamese Sentence-BERT Duplicate Bug Detector (Shared Metric Weights, Cosine Scoring)
  └─ Sub-Module 3: Developer Assignment Recommender (Component + Topic + Keyword Affinity)
                                      │
                                      ▼
Layer 4: Multi-Output Decision & Explainability (XAI)
  ├─ Sub-Module 4.1: Priority Decision & Confidence Calibrator (Softmax Temperature, Uncertainty, SLAs)
  ├─ Sub-Module 4.2: Duplicate Radar Match Visualizer (ASCII/Progress Bars, Action Badges)
  ├─ Sub-Module 4.3: Explainable AI Token Attribution Heatmap (Gradient x Input Saliency, Rationale)
  └─ Sub-Module 4.4: Generative RAG Root-Cause & Patch Advisor (Diagnostics, Citations, Ticket Dossier)
```

---

## Layer Details

### Layer 2: Dual-Stream Retrieval & Feature Extraction
- **Stream A (Subsystem Topic Routing & Context Analysis):** Reuses trained `Base_Main/extracted/lda.pkl` and `vec.pkl` to compute 10-subsystem Dirichlet posteriors with 8,192-token context capacity monitoring.
- **Stream B (Hybrid Retrieval Radar):** Fuses Meta FAISS 384-d dense embeddings (`all-MiniLM-L6-v2`) and BM25Okapi sparse lexical scoring via Reciprocal Rank Fusion ($RRF = \frac{1}{60 + \text{rank}_{\text{BM25}}} + \frac{1}{60 + \text{rank}_{\text{Dense}}}$) across 10,000 historical bug vectors.

---

### Layer 3: Multi-Task Neural Backbone & Efficient Training
- **Sub-Module 1 (Priority Classifier - P1–P5):** Multi-Class Focal Loss ($\gamma = 2.0$) with PEFT / LoRA ($r=8$) trained on RTX 2050 GPU. Checkpoint size: **1.2 MB** (~360x smaller than 440 MB BERT), eliminating the 87.9% P3 imbalance.
- **Sub-Module 2 (Siamese Duplicate Bug Detector):** Dual-branch Sentence-BERT with shared weights and calibrated similarity thresholding ($\ge 0.75$) with sub-20ms inference.
- **Sub-Module 3 (Developer Assignment Recommender):** Multi-dimensional developer affinity scoring across 10 Eclipse subsystems, outputting Top-3 developers with fix histories and actionable justifications in <2 ms.

---

### Layer 4: Multi-Output Decision & Explainability (XAI)

#### 1. Sub-Module 4.1: Priority Decision & Confidence Calibrator (`layer4_priority_decision.py`)
- **Temperature-Scaled Softmax Calibration ($T=1.05$):** Prevents deep neural network overconfidence.
- **Predictive Shannon Entropy:** Computes normalized uncertainty $H_{\text{norm}} \in [0.0, 1.0]$.
- **Prediction Margin Analysis:** Monitors top-1 vs top-2 separation ($\Delta = p_{(1)} - p_{(2)}$) to flag borderline decisions.
- **Human-in-the-Loop Triage Policy:** Distinguishes `AUTO_TRIAGE_APPROVED` from `FLAGGED_FOR_HUMAN_REVIEW`.
- **Enterprise Severity & SLA Mapping:**
  - P1: Blocker (Rank 5/5, SLA `< 4 Hours`, Channel `#critical-incident-war-room`)
  - P2: Critical (Rank 4/5, SLA `< 24 Hours`, Channel `#engineering-triage-p2`)
  - P3: Normal (Rank 3/5, SLA `< 72 Hours`, Channel `#standard-backlog`)
  - P4: Minor (Rank 2/5, SLA `Next Release`, Channel `#minor-issues`)
  - P5: Trivial (Rank 1/5, SLA `Backlog Sweep`, Channel `#backlog-polishing`)

#### 2. Sub-Module 4.2: Duplicate Radar Match Visualizer (`layer4_duplicate_visualizer.py`)
- **Visual Similarity Bars:** Formats responsive progress bars (e.g. `[█████████████░░░░░░░] 63.3%`).
- **Triaging Action Policies:**
  - `[CONFIRMED DUPLICATE]` ($\ge 75\%$) $\rightarrow$ `MERGE_AND_CLOSE` (Pointers to parent bug).
  - `[RELATED DEFECT]` ($60\% - 74\%$) $\rightarrow$ `CROSS_LINK_RELATED` (Investigate common root cause).
  - `[DISTINCT ISSUE]` ($< 60\%$) $\rightarrow$ `TRIAGE_AS_NEW` (Independent dispatch).
- **Multi-Format Output:** Generates structured JSON dictionaries and Markdown tables.

#### 3. Sub-Module 4.3: Explainable AI Token Attribution Heatmap (`layer4_xai_explainer.py`)
- **Gradient $\times$ Input Saliency:** Computes exact PyTorch autograd token-level gradient attribution $\frac{\partial y_c}{\partial e_i} \cdot e_i$ with respect to the input embeddings.
- **Saliency Triggers:** Extracts positive driving keywords (e.g. `deadlock`, `crash`, `nullpointerexception`) and mitigating tokens.
- **Natural Language Decision Rationale:** Generates human-readable explanations justifying *why* the priority was assigned.
- **Visual Markup Heatmap:** Highlights trigger tokens for enterprise dashboard rendering.

#### 4. Sub-Module 4.4: Generative RAG Root-Cause & Patch Advisor (`layer4_rag_advisor.py`)
- **Grounded Evidence Synthesis:** Fuses Topic Router, Radar matches, Developer recommender, Priority calibrator, and XAI saliency tokens.
- **Root Cause Diagnostic Hypothesis:** Technical analysis of the fault mechanism.
- **Code Remediation & Patch Steps:** Concrete, step-by-step mitigation instructions.
- **Grounding Citations:** Verifiable references `[Ref Bug #...]` preventing hallucinations.
- **Ready-to-Post Triage Comment:** Formats a complete markdown comment ready for Bugzilla, GitHub Issues, or Jira.

---

## File Structure

```
Phase2/
├── __init__.py
├── README.md
├── layer2_dual_stream.py           # Layer 2: Stream A (LDA) + Stream B (Hybrid Radar)
├── build_layer2_index.py           # Layer 2 index builder (Meta FAISS + BM25)
├── test_layer2_demo.py             # Layer 2 live demo script
├── layer3_priority_classifier.py   # Layer 3 Sub-Module 1: Focal Loss + LoRA classifier
├── train_lora_priority.py          # Layer 3 LoRA adapter trainer
├── test_submodule1_demo.py         # Layer 3 Sub-Module 1 live verification demo
├── layer3_siamese_detector.py      # Layer 3 Sub-Module 2: Siamese Duplicate Detector
├── test_submodule2_demo.py         # Layer 3 Sub-Module 2 live verification demo
├── layer3_developer_recommender.py # Layer 3 Sub-Module 3: Developer Assignment Recommender
├── test_submodule3_demo.py         # Layer 3 Sub-Module 3 live verification demo
├── layer4_priority_decision.py     # Layer 4 Sub-Module 1: Priority Decision & Calibrator
├── test_submodule4_1_demo.py       # Layer 4 Sub-Module 1 live verification demo
├── layer4_duplicate_visualizer.py  # Layer 4 Sub-Module 2: Duplicate Radar Visualizer
├── test_submodule4_2_demo.py       # Layer 4 Sub-Module 2 live verification demo
├── layer4_xai_explainer.py         # Layer 4 Sub-Module 3: Explainable AI (XAI) Attribution
├── layer4_rag_advisor.py           # Layer 4 Sub-Module 4: Generative RAG Root-Cause Advisor
├── test_layer4_demo.py             # Layer 4 Master Integration Verification Demo
└── models/
    ├── radar_index/                # Serialized Meta FAISS and BM25 indices
    └── lora_priority_adapters/     # 1.2 MB lightweight LoRA adapter weights
```

---

## Verification & Execution Commands

Run commands using the project's virtual environment:

### Layer 2 Verification:
```bash
.venv\Scripts\python.exe -m Phase2.test_layer2_demo
```

### Layer 3 Verification:
```bash
.venv\Scripts\python.exe -m Phase2.test_submodule1_demo
.venv\Scripts\python.exe -m Phase2.test_submodule2_demo
.venv\Scripts\python.exe -m Phase2.test_submodule3_demo
```

### Layer 4 Individual Sub-Module Verification:
```bash
.venv\Scripts\python.exe -m Phase2.test_submodule4_1_demo
.venv\Scripts\python.exe -m Phase2.test_submodule4_2_demo
```

### Layer 4 Master Integration Verification (All 4 Outputs):
```bash
.venv\Scripts\python.exe -m Phase2.test_layer4_demo
```
