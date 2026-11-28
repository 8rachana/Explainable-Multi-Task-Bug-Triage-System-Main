# Explainable Multi-Task Bug Report Prioritization and Triage System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-EE4C2C.svg)](https://pytorch.org/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)]()

An autonomous, multi-task AI system for intelligent defect triage in modern enterprise software repositories. It unifies priority prediction, sub-second duplicate detection, developer routing, and transparent token explainability into a single real-time pipeline.

---

## 🌟 Key Capabilities

1. **Priority & Severity Classification (P1–P5):** Resolves majority-class imbalance to accurately detect critical P1 Blocker bugs that standard machine learning models miss.
2. **Sub-Second Duplicate Detection:** Uses Siamese Sentence-BERT to detect duplicate and near-duplicate reports instantly, preventing redundant developer effort.
3. **Smart Developer Routing:** Recommends the top-suited domain maintainers based on subsystem expertise and active sprint load.
4. **Explainable AI (XAI):** Exposes token attribution heatmaps highlighting the exact keywords (e.g., *deadlock*, *heap freeze*) driving the classification.

---

## 🚀 How to Run the Dashboard

You can run the interactive web dashboard using either of the following methods:

### Method 1: Instant In-Browser Launch (Zero Setup Required - Recommended)
1. Navigate to the `ui_improved/` folder.
2. Double-click or open **`ui_improved/index.html`** in any web browser (Google Chrome, Microsoft Edge, Firefox, or Safari).
*Loads immediately via React 18 CDN with no package installation or server required.*

### Method 2: Local Python Web Server
If you prefer serving via a local localhost URL:
```bash
python ui_improved/server.py
```
Then open your browser and navigate to:  
👉 **`http://localhost:8080/ui_improved/index.html`**

---

## 💻 Command-Line (CLI) Inference

To run live triage on a single defect report from the terminal:

```bash
# 1. Set up virtual environment (optional)
python -m venv .venv
source .venv/bin/activate       # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Run single-bug live triage
python predict_live_bug.py
```
