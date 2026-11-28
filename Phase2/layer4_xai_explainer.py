"""
Phase 2 - Layer 4: Multi-Output Decision & Explainability (XAI)
Sub-Module 3: Explainable AI (XAI) Token Attribution Heatmap
Project: Explainable Multi-Task Bug Report Prioritization and Triage System

Responsibilities:
1. Computes token-level gradient attribution (Gradient x Input Saliency) on the LoRA neural backbone.
2. Identifies top positive driving tokens (words increasing priority, e.g. 'deadlock', 'crash')
   and top mitigating tokens (words reducing priority, e.g. 'typo', 'cosmetic').
3. Generates normalized saliency attribution scores [0.0, 1.0].
4. Renders visual ASCII / Markdown heatmaps and HTML-ready color tokens.
5. Formulates an automated XAI Natural Language Decision Rationale.
"""

import os
import sys
import math
import numpy as np
import torch
import torch.nn.functional as F
from typing import Dict, Any, List, Optional, Tuple

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from Phase2.layer3_priority_classifier import (
    Phase2PriorityClassifier,
    PRIORITY_TO_ID,
    ID_TO_PRIORITY
)

# Common subword / punctuation tokens to filter from key feature lists
STOP_SUBWORDS = {"[cls]", "[sep]", "[pad]", ".", ",", ":", ";", "(", ")", "-", "_", "/", "'", '"', "the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or", "is", "was", "are", "with", "by"}


class PriorityXAIExplainer:
    """
    Sub-Module 4.3: Computes token-level feature attributions to provide
    verifiable explanations of priority predictions.
    """
    def __init__(
        self,
        classifier: Optional[Phase2PriorityClassifier] = None,
        adapter_dir: str = r"Phase2\models\lora_priority_adapters"
    ):
        if classifier is not None:
            self.classifier = classifier
        else:
            self.classifier = Phase2PriorityClassifier(
                base_model_name="bert-base-uncased",
                lora_rank=8,
                adapter_dir=adapter_dir if os.path.exists(adapter_dir) else None
            )
        self.device = self.classifier.device
        self.tokenizer = self.classifier.tokenizer
        self.model = self.classifier.model

    def explain(
        self,
        text: str,
        target_priority: Optional[str] = None,
        top_n_keywords: int = 5,
        max_length: int = 128
    ) -> Dict[str, Any]:
        """
        Computes token-level Gradient x Input saliency for the target priority class.
        If target_priority is None, explains the model's top predicted class.
        """
        self.model.eval()
        
        # 1. Tokenize input
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding=False,
            max_length=max_length,
            return_tensors="pt"
        ).to(self.device)

        input_ids = encoding["input_ids"]
        attention_mask = encoding["attention_mask"]
        tokens = self.tokenizer.convert_ids_to_tokens(input_ids[0])

        # 2. Get input embeddings with gradient tracking
        input_embeddings_layer = self.model.get_input_embeddings()
        inputs_embeds = input_embeddings_layer(input_ids).detach()
        inputs_embeds.requires_grad = True

        # 3. Forward pass with inputs_embeds
        outputs = self.model(
            inputs_embeds=inputs_embeds,
            attention_mask=attention_mask
        )
        logits = outputs.logits
        probs = F.softmax(logits, dim=-1).squeeze(0).detach().cpu().numpy()

        # Determine target class
        if target_priority is not None and target_priority in PRIORITY_TO_ID:
            target_class_id = PRIORITY_TO_ID[target_priority]
        else:
            target_class_id = int(np.argmax(probs))

        pred_priority = ID_TO_PRIORITY[target_class_id]

        # 4. Backward pass on target logit to compute gradients w.r.t embeddings
        self.model.zero_grad()
        target_logit = logits[0, target_class_id]
        target_logit.backward()

        # 5. Gradient * Input attribution calculation:
        # Attribution_i = sum_d ( grad_{i,d} * embed_{i,d} )
        grads = inputs_embeds.grad[0] # shape: (seq_len, hidden_dim)
        embeds = inputs_embeds[0]     # shape: (seq_len, hidden_dim)
        raw_attributions = (grads * embeds).sum(dim=-1).detach().cpu().numpy()

        # 6. Normalize attributions to [0.0, 1.0] for human interpretability
        # Positive values push toward target priority; negative push away
        abs_max = np.max(np.abs(raw_attributions)) + 1e-12
        normalized_attributions = raw_attributions / abs_max

        # 7. Aggregate subwords & filter punctuation
        token_attributions = []
        for token, raw_val, norm_val in zip(tokens, raw_attributions, normalized_attributions):
            token_clean = token.lower()
            token_attributions.append({
                "token": token,
                "clean_token": token_clean.replace("##", ""),
                "raw_score": float(raw_val),
                "importance": float(norm_val),
                "abs_importance": float(abs(norm_val)),
                "is_stop": token_clean in STOP_SUBWORDS or len(token_clean) <= 1
            })

        # 8. Extract Top Positive Driving Tokens (excluding subword punctuation/stopwords)
        informative_tokens = [t for t in token_attributions if not t["is_stop"]]
        sorted_tokens = sorted(informative_tokens, key=lambda x: x["importance"], reverse=True)

        top_driving = sorted_tokens[:top_n_keywords]
        top_suppressing = sorted(informative_tokens, key=lambda x: x["importance"])[:top_n_keywords]

        # 9. Synthesize Human-Readable XAI Decision Rationale
        driving_words = [t["clean_token"] for t in top_driving if t["importance"] > 0]
        if driving_words:
            words_str = ", ".join([f"'{w}'" for w in driving_words[:4]])
            rationale = (
                f"Prediction '{pred_priority}' was primarily triggered by critical saliency tokens: {words_str}. "
                f"These tokens exhibited the strongest positive gradient attribution toward priority {pred_priority}."
            )
        else:
            rationale = f"Prediction '{pred_priority}' was guided by diffuse contextual semantics across the report."

        # 10. Generate Visual Heatmap Representation
        heatmap_markup = self.generate_heatmap_markup(token_attributions)

        return {
            "explained_priority": pred_priority,
            "target_class_id": target_class_id,
            "probability": float(probs[target_class_id]),
            "probability_pct": round(float(probs[target_class_id]) * 100, 2),
            "top_driving_tokens": [
                {"token": t["clean_token"], "attribution": round(t["importance"], 4)} for t in top_driving
            ],
            "top_suppressing_tokens": [
                {"token": t["clean_token"], "attribution": round(t["importance"], 4)} for t in top_suppressing
            ],
            "xai_decision_rationale": rationale,
            "token_attributions": token_attributions,
            "heatmap_markup": heatmap_markup
        }

    @staticmethod
    def generate_heatmap_markup(token_attributions: List[Dict[str, Any]]) -> str:
        """
        Renders an ASCII text heatmap highlighting high-importance tokens.
        Tokens with high attribution (>= 0.35) are bracketed: [TOKEN(score)].
        """
        rendered_words = []
        for t in token_attributions:
            tok = t["token"]
            if tok in ["[CLS]", "[SEP]", "[PAD]"]:
                continue
            
            # Handle BERT subwords (##)
            if tok.startswith("##"):
                clean = tok[2:]
            else:
                clean = tok

            score = t["importance"]
            if score >= 0.40:
                rendered_words.append(f"**[{clean} +{score:.2f}]**")
            elif score <= -0.40:
                rendered_words.append(f"*({clean} {score:.2f})*")
            else:
                rendered_words.append(clean)

        return " ".join(rendered_words)
