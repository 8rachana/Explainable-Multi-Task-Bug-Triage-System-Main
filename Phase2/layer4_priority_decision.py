"""
Phase 2 - Layer 4: Multi-Output Decision & Explainability (XAI)
Sub-Module 1: Priority Decision & Confidence Calibrator
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Responsibilities:
1. Wraps the Layer 3 Sub-Module 1 LoRA Priority Classifier.
2. Applies Temperature-Scaled Softmax Calibration to prevent neural network overconfidence.
3. Computes Normalized Predictive Shannon Entropy (Uncertainty Estimation).
4. Calculates Top-1 vs Top-2 Prediction Margin.
5. Implements Human-in-the-Loop Triage Flags (Auto-Triage vs Flagged for Engineering Review).
6. Maps Ordinal Severity Index (1-5) and Industry SLA Recommendations.
"""

import os
import sys
import math
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer3_priority_classifier import (
    Phase2PriorityClassifier,
    PRIORITY_TO_ID,
    ID_TO_PRIORITY,
    PRIORITY_DESCRIPTIONS
)

# Industry SLA and Severity Index mapping for Enterprise Bug Triage
SLA_POLICY = {
    "P1": {
        "severity_name": "Blocker / Showstopper",
        "severity_rank": 5,
        "target_sla": "< 4 Hours",
        "escalation_channel": "#critical-incident-war-room",
        "action_guidance": "Immediate dispatch. Halt release pipeline if in release freeze."
    },
    "P2": {
        "severity_name": "Critical / Major",
        "severity_rank": 4,
        "target_sla": "< 24 Hours",
        "escalation_channel": "#engineering-triage-p2",
        "action_guidance": "Schedule in current active sprint. Assign senior module owner."
    },
    "P3": {
        "severity_name": "Normal / Standard",
        "severity_rank": 3,
        "target_sla": "< 72 Hours (1 Sprint cycle)",
        "escalation_channel": "#standard-backlog",
        "action_guidance": "Standard triage review. Add to upcoming sprint planning."
    },
    "P4": {
        "severity_name": "Minor / Cosmetic",
        "severity_rank": 2,
        "target_sla": "Next Minor Release (1-2 Sprints)",
        "escalation_channel": "#minor-issues",
        "action_guidance": "Good first issue for contributors or junior maintainers."
    },
    "P5": {
        "severity_name": "Trivial / Documentation",
        "severity_rank": 1,
        "target_sla": "Backlog (No Immediate Deadline)",
        "escalation_channel": "#backlog-polishing",
        "action_guidance": "Batch with general documentation / cosmetic polishing sweeps."
    }
}


class PriorityDecisionCalibrator:
    """
    Sub-Module 4.1: Calibrates priority predictions, calculates predictive uncertainty,
    and makes safety-critical Human-in-the-Loop triage routing decisions.
    """
    def __init__(
        self,
        classifier: Optional[Phase2PriorityClassifier] = None,
        adapter_dir: str = r"Phase2\models\lora_priority_adapters",
        temperature: float = 1.15,
        min_confidence_threshold: float = 0.50,
        min_margin_threshold: float = 0.12,
        max_uncertainty_threshold: float = 0.70
    ):
        """
        Args:
            classifier: Pre-instantiated Phase2PriorityClassifier instance (optional)
            adapter_dir: Path to trained LoRA adapter weights
            temperature: Temperature scaling factor (T >= 1.0 softens logits to calibrate probabilities)
            min_confidence_threshold: Minimum confidence for autonomous auto-triage
            min_margin_threshold: Minimum difference between top-1 and top-2 probabilities
            max_uncertainty_threshold: Maximum normalized Shannon entropy before flagging
        """
        self.temperature = max(1.0, float(temperature))
        self.min_confidence_threshold = min_confidence_threshold
        self.min_margin_threshold = min_margin_threshold
        self.max_uncertainty_threshold = max_uncertainty_threshold

        if classifier is not None:
            self.classifier = classifier
        else:
            self.classifier = Phase2PriorityClassifier(
                base_model_name="bert-base-uncased",
                lora_rank=8,
                adapter_dir=adapter_dir if os.path.exists(adapter_dir) else None
            )

    @staticmethod
    def compute_normalized_entropy(probs: np.ndarray) -> float:
        """
        Calculates normalized Shannon entropy H_norm in [0.0, 1.0].
        0.0 = Absolute certainty (100% on one class).
        1.0 = Complete uncertainty (equal uniform distribution across all K classes).
        """
        k = len(probs)
        if k <= 1:
            return 0.0
        # Avoid log(0) with tiny epsilon
        eps = 1e-12
        p = np.clip(probs, eps, 1.0)
        p = p / np.sum(p)
        entropy = -float(np.sum(p * np.log(p)))
        max_entropy = math.log(k)
        return float(np.clip(entropy / max_entropy, 0.0, 1.0))

    def evaluate_triage_decision(
        self,
        sorted_probs: List[Tuple[str, float]],
        uncertainty: float
    ) -> Tuple[str, str, bool]:
        """
        Evaluates whether a priority prediction meets safety standards for Auto-Triage
        or requires escalation to a Human Triage Engineer.
        """
        top1_label, top1_prob = sorted_probs[0]
        top2_label, top2_prob = sorted_probs[1]
        margin = top1_prob - top2_prob

        # Decision rule engine
        if top1_prob < self.min_confidence_threshold:
            status = "FLAGGED_FOR_HUMAN_REVIEW"
            reason = f"Low confidence prediction ({top1_prob*100:.1f}% < {self.min_confidence_threshold*100:.0f}% threshold). Potential out-of-distribution defect."
            needs_human = True
        elif margin < self.min_margin_threshold:
            status = "FLAGGED_FOR_HUMAN_REVIEW"
            reason = f"Borderline distinction between {top1_label} ({top1_prob*100:.1f}%) and {top2_label} ({top2_prob*100:.1f}%). Margin ({margin*100:.1f}%) is below {self.min_margin_threshold*100:.0f}% safety margin."
            needs_human = True
        elif uncertainty > self.max_uncertainty_threshold:
            status = "FLAGGED_FOR_HUMAN_REVIEW"
            reason = f"High predictive uncertainty (Entropy = {uncertainty:.2f} > {self.max_uncertainty_threshold:.2f}). Probability mass is fragmented across multiple tiers."
            needs_human = True
        else:
            status = "AUTO_TRIAGE_APPROVED"
            reason = f"High confidence decision ({top1_prob*100:.1f}%). Strong separation (+{margin*100:.1f}%) over runner-up {top2_label} with low predictive uncertainty."
            needs_human = False

        return status, reason, needs_human

    def calibrate_and_decide(self, text: str) -> Dict[str, Any]:
        """
        Performs end-to-end priority inference, calibration, uncertainty assessment,
        and generates the final decision payload.
        """
        # Step 1: Run neural backbone prediction
        raw_pred = self.classifier.predict(text)
        raw_probs_dict = raw_pred["class_probabilities"]
        
        # Step 2: Extract probabilities as array
        classes = ["P1", "P2", "P3", "P4", "P5"]
        probs_arr = np.array([raw_probs_dict[c] for c in classes], dtype=np.float64)

        # Step 3: Temperature calibration if T != 1.0
        if abs(self.temperature - 1.0) > 1e-4:
            # Reconstruct unnormalized log-space, apply temperature, re-softmax
            eps = 1e-12
            logits = np.log(np.clip(probs_arr, eps, 1.0))
            scaled_logits = logits / self.temperature
            exp_scaled = np.exp(scaled_logits - np.max(scaled_logits))
            calibrated_probs = exp_scaled / np.sum(exp_scaled)
        else:
            calibrated_probs = probs_arr

        # Step 4: Sort classes by calibrated probability
        sorted_indices = np.argsort(-calibrated_probs)
        sorted_pairs = [(classes[i], float(calibrated_probs[i])) for i in sorted_indices]
        
        top1_priority, top1_prob = sorted_pairs[0]
        top2_priority, top2_prob = sorted_pairs[1]
        prediction_margin = float(top1_prob - top2_prob)

        # Step 5: Uncertainty estimation
        uncertainty = self.compute_normalized_entropy(calibrated_probs)

        # Step 6: Triage policy evaluation
        triage_status, triage_reason, needs_human = self.evaluate_triage_decision(
            sorted_pairs, uncertainty
        )

        # Step 7: SLA & Severity mapping
        sla_info = SLA_POLICY.get(top1_priority, SLA_POLICY["P3"])

        return {
            "predicted_priority": top1_priority,
            "severity_name": sla_info["severity_name"],
            "severity_rank": sla_info["severity_rank"],
            "confidence": round(top1_prob, 4),
            "confidence_pct": round(top1_prob * 100, 2),
            "top2_priority": top2_priority,
            "top2_confidence_pct": round(top2_prob * 100, 2),
            "prediction_margin_pct": round(prediction_margin * 100, 2),
            "uncertainty_score": round(uncertainty, 4),
            "triage_status": triage_status,
            "triage_reason": triage_reason,
            "needs_human_triage": needs_human,
            "target_sla": sla_info["target_sla"],
            "escalation_channel": sla_info["escalation_channel"],
            "action_guidance": sla_info["action_guidance"],
            "calibrated_distribution": {
                c: round(float(calibrated_probs[i]), 4) for i, c in enumerate(classes)
            }
        }
