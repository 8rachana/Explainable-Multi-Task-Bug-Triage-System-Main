"""
Dataset Ingestion, Cleaning, and Preprocessing Pipeline
Based on Layer 1 of the Software Architecture and Base_Main base paper.
"""

import os
import re
import string
import urllib.request
import zipfile
import pandas as pd
import numpy as np
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from tqdm import tqdm

DATA_RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
DATA_PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'processed')
REU_EXTRACTED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Base_Main', 'extracted')

DATASET_URL = 'https://raw.githubusercontent.com/logpai/bughub/master/EclipsePlatform/eclipse_platform.zip'
ZIP_PATH = os.path.join(DATA_RAW_DIR, 'eclipse_platform.zip')
CSV_PATH = os.path.join(DATA_RAW_DIR, 'eclipse_platform.csv')


def download_and_extract():
    """Downloads the EclipsePlatform bug dataset if not present, and extracts CSV."""
    os.makedirs(DATA_RAW_DIR, exist_ok=True)
    os.makedirs(DATA_PROCESSED_DIR, exist_ok=True)
    os.makedirs(REU_EXTRACTED_DIR, exist_ok=True)

    if not os.path.exists(ZIP_PATH):
        print(f"[1/4] Downloading dataset from {DATASET_URL}...")
        urllib.request.urlretrieve(DATASET_URL, ZIP_PATH)
        print(f"Downloaded successfully: {os.path.getsize(ZIP_PATH) / (1024 * 1024):.2f} MB")
    else:
        print(f"[1/4] Dataset zip archive already exists at {ZIP_PATH}")

    if not os.path.exists(CSV_PATH):
        print("Extracting eclipse_platform.csv...")
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(DATA_RAW_DIR)
        print(f"Extracted CSV to {CSV_PATH}")
    else:
        print(f"CSV already extracted at {CSV_PATH}")


class TextPreprocessor:
    def __init__(self):
        # Ensure NLTK resources
        for res in ['stopwords', 'punkt', 'punkt_tab', 'wordnet', 'omw-1.4']:
            try:
                nltk.download(res, quiet=True)
            except Exception:
                pass

        self.stop_words = set(stopwords.words('english'))
        # Custom domain stop punctuation
        self.punctuation = set(string.punctuation + '``' + "''" + '`' + '/' + '\\')
        self.lemmatizer = WordNetLemmatizer()

    def clean_text(self, text: str) -> str:
        """Regex normalization and token sanitization."""
        if not isinstance(text, str) or pd.isna(text):
            return ""

        # Remove URLs
        text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
        # Remove stack trace addresses / hex codes (e.g. 0x0045f, 1GE6IRL)
        text = re.sub(r'\b0x[0-9a-fA-F]+\b', ' ', text)
        # Replace non-alphanumeric characters with spaces (preserve alphanumeric)
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip().lower()
        return text

    def tokenize_and_lemmatize(self, text: str) -> str:
        """Tokenize, remove stopwords, lemmatize, and return sanitized string."""
        cleaned = self.clean_text(text)
        if not cleaned:
            return ""

        tokens = word_tokenize(cleaned)
        filtered_tokens = [
            self.lemmatizer.lemmatize(word)
            for word in tokens
            if word not in self.stop_words and word not in self.punctuation and len(word) > 1
        ]
        return " ".join(filtered_tokens)


def prepare_data():
    download_and_extract()

    print("[2/4] Loading raw dataset...")
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded raw dataset with {len(df):,} records and columns: {list(df.columns)}")

    # Filter out invalid or missing priorities
    valid_priorities = {'P1', 'P2', 'P3', 'P4', 'P5'}
    df = df[df['Priority'].isin(valid_priorities)].copy()
    print(f"Filtered to standard priority records (P1-P5): {len(df):,} records")

    # Priority distribution
    priority_counts = df['Priority'].value_counts().to_dict()
    print(f"Priority distribution: {priority_counts}")

    # Map priority labels
    label_map = {'P1': 1, 'P2': 2, 'P3': 3, 'P4': 4, 'P5': 5}
    df['Priority_Label'] = df['Priority'].map(label_map)

    # Multi-field Feature Fusion: Combine Title + Component + Description
    print("[3/4] Performing Multi-Field Feature Fusion & NLP Sanitization...")
    df['Title'] = df['Title'].fillna('')
    df['Component'] = df['Component'].fillna('')
    df['Description'] = df['Description'].fillna('')

    df['Combined_Raw'] = df['Title'] + ' ' + df['Component'] + ' ' + df['Description']

    # Preprocessing with progress bar
    preprocessor = TextPreprocessor()
    tqdm.pandas(desc="Sanitizing & Lemmatizing text")
    df['Combined_Text'] = df['Combined_Raw'].progress_apply(preprocessor.tokenize_and_lemmatize)

    # Filter out empty texts
    df = df[df['Combined_Text'].str.strip().str.len() > 0].copy()

    # Sort chronologically by Created_time if available
    if 'Created_time' in df.columns:
        df['Created_time'] = pd.to_datetime(df['Created_time'], errors='coerce')
        df = df.sort_values(by='Created_time').reset_index(drop=True)

    print(f"[4/4] Performing Train/Test Splitting (80/20)...")
    split_idx = int(0.8 * len(df))
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    print(f"Train samples: {len(train_df):,}")
    print(f"Test samples: {len(test_df):,}")

    # Save to data/processed/
    train_df.to_csv(os.path.join(DATA_PROCESSED_DIR, 'train_dataset.csv'), index=False)
    test_df.to_csv(os.path.join(DATA_PROCESSED_DIR, 'test_dataset.csv'), index=False)
    train_df[['Priority', 'Priority_Label']].to_csv(os.path.join(DATA_PROCESSED_DIR, 'train_priority.csv'), index=False)
    test_df[['Priority', 'Priority_Label']].to_csv(os.path.join(DATA_PROCESSED_DIR, 'test_priority.csv'), index=False)

    # Also mirror into Base_Main/extracted for full compatibility with existing repo code
    train_df.to_csv(os.path.join(REU_EXTRACTED_DIR, 'train_dataset.csv'), index=False)
    test_df.to_csv(os.path.join(REU_EXTRACTED_DIR, 'test_dataset.csv'), index=False)
    train_df[['Priority', 'Priority_Label']].to_csv(os.path.join(REU_EXTRACTED_DIR, 'train_priority.csv'), index=False)
    test_df[['Priority', 'Priority_Label']].to_csv(os.path.join(REU_EXTRACTED_DIR, 'test_priority.csv'), index=False)
    df.to_csv(os.path.join(REU_EXTRACTED_DIR, 'eclipse_platform.csv'), index=False)

    print("\n[SUCCESS] Dataset preparation complete!")
    print(f"Processed files saved to: {DATA_PROCESSED_DIR} and {REU_EXTRACTED_DIR}")


if __name__ == '__main__':
    prepare_data()
