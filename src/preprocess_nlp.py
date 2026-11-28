"""
Text Cleaning and NLP Preprocessing Module
Implements Layer 1: Regex Normalization, Multi-Field Feature Fusion, Token Sanitization & Lemmatization.
"""

import os
import re
import string
import time
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
import numpy as np
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer
from tqdm import tqdm

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(PROJECT_ROOT, 'data', 'raw', 'eclipse_platform.csv')
DATA_PROCESSED_DIR = os.path.join(PROJECT_ROOT, 'data', 'processed')
REU_EXTRACTED_DIR = os.path.join(PROJECT_ROOT, 'Base_Main', 'extracted')


def init_nltk():
    for pkg in ['stopwords', 'punkt', 'punkt_tab', 'wordnet', 'omw-1.4']:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass


# Global worker variables for multiprocessing
_stop_words = None
_punctuation = None
_lemmatizer = None


def init_worker():
    global _stop_words, _punctuation, _lemmatizer
    init_nltk()
    _stop_words = set(stopwords.words('english'))
    _punctuation = set(string.punctuation + '``' + "''" + '`' + '/' + '\\' + '\t' + '\n')
    _lemmatizer = WordNetLemmatizer()


def clean_and_lemmatize_text(text: str) -> str:
    """Performs regex cleaning, tokenization, stop-word removal, and WordNet lemmatization."""
    if not isinstance(text, str) or not text.strip():
        return ""

    # 1. Regex Normalization
    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    # Remove hex codes / memory pointers (e.g., 0x004aef, 1GE6IRL style if attached to numbers)
    text = re.sub(r'\b0x[0-9a-fA-F]+\b', ' ', text)
    # Replace non-alphanumeric characters with spaces
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    # Lowercase & normalize spaces
    text = text.lower()
    
    # 2. Token sanitization & Lemmatization
    tokens = text.split()
    cleaned_tokens = []
    for word in tokens:
        if word not in _stop_words and len(word) > 1 and not word.isdigit():
            lemma = _lemmatizer.lemmatize(word)
            if len(lemma) > 1:
                cleaned_tokens.append(lemma)

    return " ".join(cleaned_tokens)


def process_chunk(texts):
    return [clean_and_lemmatize_text(t) for t in texts]


def run_preprocessing():
    os.makedirs(DATA_PROCESSED_DIR, exist_ok=True)
    os.makedirs(REU_EXTRACTED_DIR, exist_ok=True)

    print("=" * 65)
    print("STEP 2: TEXT CLEANING & NLP PREPROCESSING")
    print("=" * 65)

    print(f"Loading raw dataset from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {len(df):,} bug reports.")

    # Filter to standard priority labels (P1 - P5)
    valid_priorities = {'P1', 'P2', 'P3', 'P4', 'P5'}
    df = df[df['Priority'].isin(valid_priorities)].copy()
    print(f"Retained {len(df):,} valid P1-P5 bug reports.")

    # Multi-field Feature Fusion: Combine Title, Component, and Description
    print("\nApplying Multi-Field Feature Fusion (Title + Component + Description)...")
    title = df['Title'].fillna('').astype(str)
    comp = df['Component'].fillna('').astype(str)
    desc = df['Description'].fillna('').astype(str)
    
    df['Combined_Raw'] = title + " " + comp + " " + desc

    # Parallel NLP Preprocessing
    print("\nExecuting Regex Normalization, Token Sanitization & WordNet Lemmatization...")
    start_time = time.time()
    
    # Process in parallel using CPU cores
    cpu_count = min(os.cpu_count() or 4, 8)
    print(f"Utilizing {cpu_count} CPU worker processes...")

    texts = df['Combined_Raw'].tolist()
    chunk_size = 5000
    chunks = [texts[i:i + chunk_size] for i in range(0, len(texts), chunk_size)]

    processed_texts = []
    with ProcessPoolExecutor(max_workers=cpu_count, initializer=init_worker) as executor:
        futures = executor.map(process_chunk, chunks)
        for chunk_result in tqdm(futures, total=len(chunks), desc="Processing Chunks"):
            processed_texts.extend(chunk_result)

    df['Combined_Text'] = processed_texts
    elapsed = time.time() - start_time
    print(f"Preprocessing completed in {elapsed:.2f} seconds ({len(df) / elapsed:.1f} samples/sec).")

    # Filter empty texts
    initial_count = len(df)
    df = df[df['Combined_Text'].str.strip().str.len() > 0].copy()
    print(f"Filtered {initial_count - len(df)} empty/unusable records. Final clean records: {len(df):,}")

    # Display comparison
    print("\n" + "-" * 65)
    print("SAMPLE COMPARISON (BEFORE vs AFTER PREPROCESSING):")
    print("-" * 65)
    for idx in range(min(3, len(df))):
        print(f"\n[Bug #{df['Issue_id'].iloc[idx]} | Priority: {df['Priority'].iloc[idx]} | Component: {df['Component'].iloc[idx]}]")
        print(f"  RAW TEXT (Truncated):   {df['Combined_Raw'].iloc[idx][:120]}...")
        print(f"  CLEANED & LEMMATIZED:   {df['Combined_Text'].iloc[idx][:120]}...")

    # Save preprocessed corpus
    preprocessed_path = os.path.join(DATA_PROCESSED_DIR, 'preprocessed_corpus.csv')
    df.to_csv(preprocessed_path, index=False)
    print("\n" + "=" * 65)
    print(f"Saved preprocessed corpus to: {preprocessed_path}")
    print("Text Cleaning & NLP Preprocessing Completed Successfully!")
    print("=" * 65)


if __name__ == '__main__':
    run_preprocessing()
