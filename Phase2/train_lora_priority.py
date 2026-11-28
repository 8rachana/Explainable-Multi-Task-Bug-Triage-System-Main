"""
Phase 2 - Layer 3: Train LoRA Priority Classifier with Focal Loss
Trains lightweight parameter-efficient LoRA adapters (<60 MB) using Multi-Class Focal Loss.
"""

import os
import sys
import time
import torch
import pandas as pd
from torch.utils.data import DataLoader
from torch.optim import AdamW
from transformers import get_linear_schedule_with_warmup

from Phase2.layer3_priority_classifier import (
    Phase2PriorityClassifier,
    BugPriorityDataset,
    PRIORITY_TO_ID
)

DATASET_PATH = r"Base_Main\extracted\train_dataset.csv"
OUTPUT_ADAPTER_DIR = r"Phase2\models\lora_priority_adapters"

def train_lora_classifier(max_samples: int = 2500, epochs: int = 2, batch_size: int = 16, lr: float = 3e-4):
    print("=" * 75)
    print("PHASE 2 - LAYER 3: TRAINING LORA PRIORITY CLASSIFIER (FOCAL LOSS)")
    print("=" * 75)
    
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")
        
    print(f"Loading training dataset from {DATASET_PATH}...")
    df = pd.read_csv(DATASET_PATH)
    
    # Filter valid priorities P1 to P5
    df = df[df["Priority"].isin(PRIORITY_TO_ID.keys())].copy()
    
    # Stratified / Balanced sampling across all priority levels to ensure minority representation
    sampled_dfs = []
    samples_per_class = max_samples // 5
    for p in ["P1", "P2", "P3", "P4", "P5"]:
        sub_df = df[df["Priority"] == p]
        count = min(len(sub_df), samples_per_class)
        sampled_dfs.append(sub_df.sample(n=count, random_state=42))
        
    train_df = pd.concat(sampled_dfs).sample(frac=1.0, random_state=42).reset_index(drop=True)
    print(f"Training on {len(train_df):,} samples with balanced priority representation:")
    print(train_df["Priority"].value_counts().to_dict())
    
    # Initialize Model
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\nTarget Hardware: {device.upper()}")
    classifier = Phase2PriorityClassifier(
        base_model_name="bert-base-uncased",
        lora_rank=8,
        alpha_weights=torch.ones(5),
        device=device
    )
    
    # Create Dataset & DataLoader
    texts = train_df["Combined_Text"].astype(str).tolist()
    labels = [PRIORITY_TO_ID[p] for p in train_df["Priority"]]
    dataset = BugPriorityDataset(texts, labels, classifier.tokenizer, max_length=128)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    # Optimizer & Scheduler (Only LoRA parameters are optimized)
    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, classifier.model.parameters()), lr=lr)
    total_steps = len(dataloader) * epochs
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=int(0.1 * total_steps), num_training_steps=total_steps)
    
    # Training Loop
    print("\nStarting LoRA Fine-Tuning with Multi-Class Focal Loss...")
    start_time = time.time()
    classifier.model.train()
    
    step = 0
    running_loss = 0.0
    for epoch in range(epochs):
        for batch in dataloader:
            step += 1
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            target_labels = batch["label"].to(device)
            
            optimizer.zero_grad()
            outputs = classifier.model(input_ids=input_ids, attention_mask=attention_mask)
            logits = outputs.logits
            
            # Compute Focal Loss (gamma=2.0, alpha_t class weighted)
            loss = classifier.focal_loss(logits, target_labels)
            loss.backward()
            optimizer.step()
            scheduler.step()
            
            running_loss += loss.item()
            if step % 25 == 0 or step == total_steps:
                avg_loss = running_loss / 25
                print(f"  Step [{step:3d}/{total_steps:3d}] - Focal Loss: {avg_loss:.4f} (Elapsed: {time.time()-start_time:.1f}s)")
                running_loss = 0.0

    # Save lightweight LoRA adapter
    classifier.save_lora_adapters(OUTPUT_ADAPTER_DIR)
    
    elapsed = time.time() - start_time
    print(f"\nDone! LoRA adapters successfully trained and saved in {elapsed:.1f}s.")
    print(f"Adapter Location: {os.path.abspath(OUTPUT_ADAPTER_DIR)}")
    print("=" * 75)

if __name__ == "__main__":
    train_lora_classifier(max_samples=1500, epochs=1, batch_size=16)
