"""
Downloads and extracts the BugHub Eclipse Platform raw dataset.
"""

import os
import urllib.request
import zipfile
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(PROJECT_ROOT, 'data', 'raw')
REU_EXTRACTED_DIR = os.path.join(PROJECT_ROOT, 'Base_Main', 'extracted')

DATASET_URL = 'https://raw.githubusercontent.com/logpai/bughub/master/EclipsePlatform/eclipse_platform.zip'
ZIP_PATH = os.path.join(DATA_RAW_DIR, 'eclipse_platform.zip')
CSV_PATH = os.path.join(DATA_RAW_DIR, 'eclipse_platform.csv')


def download_dataset():
    os.makedirs(DATA_RAW_DIR, exist_ok=True)
    os.makedirs(REU_EXTRACTED_DIR, exist_ok=True)

    print("=" * 60)
    print("STEP 1: ACQUIRING RAW DATASET")
    print("=" * 60)

    # 1. Download ZIP if not present
    if not os.path.exists(ZIP_PATH):
        print(f"Downloading from: {DATASET_URL}")
        
        def reporthook(count, block_size, total_size):
            percent = int(count * block_size * 100 / total_size) if total_size > 0 else 0
            downloaded_mb = count * block_size / (1024 * 1024)
            total_mb = total_size / (1024 * 1024) if total_size > 0 else 0
            print(f"\rDownloading: {percent}% [{downloaded_mb:.1f} MB / {total_mb:.1f} MB]", end='', flush=True)

        urllib.request.urlretrieve(DATASET_URL, ZIP_PATH, reporthook=reporthook)
        print(f"\nDownload complete: {os.path.getsize(ZIP_PATH) / (1024 * 1024):.2f} MB")
    else:
        print(f"ZIP file already downloaded at: {ZIP_PATH} ({os.path.getsize(ZIP_PATH) / (1024 * 1024):.2f} MB)")

    # 2. Extract CSV
    print("\nExtracting eclipse_platform.csv...")
    with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
        zip_ref.extractall(DATA_RAW_DIR)
        zip_ref.extractall(REU_EXTRACTED_DIR)

    print(f"Extracted to: {CSV_PATH}")

    # 3. Read and inspect basic dataset summary
    print("\nLoading dataset metadata...")
    df = pd.read_csv(CSV_PATH)
    print(f"Total Bug Reports: {len(df):,}")
    print(f"Columns: {list(df.columns)}")
    print("\nPriority Label Counts in Raw Data:")
    print(df['Priority'].value_counts(dropna=False))
    print("\nComponent Distribution (Top 10):")
    print(df['Component'].value_counts(dropna=False).head(10))
    print("\nSample Bug Report (First Record):")
    for col in ['Issue_id', 'Priority', 'Component', 'Title', 'Created_time']:
        print(f"  {col}: {df[col].iloc[0]}")
    print("=" * 60)
    print("Raw Dataset Acquisition Completed Successfully!")
    print("=" * 60)


if __name__ == '__main__':
    download_dataset()
