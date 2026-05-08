"""
Generate dummy ISL dataset - Standalone Script

Run this script to generate the synthetic training dataset.
This creates the dummy_isl_dataset.csv in the dataset folder.

Usage:
    python dataset_generator.py

Output:
    ../dataset/dummy_isl_dataset.csv (1000 samples)
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from dataset_generator import generate_dataset

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("ISL Translator - Dummy Dataset Generator")
    print("=" * 60)
    print("\nGenerating synthetic ISL landmark dataset...")
    print("This data mimics real MediaPipe output for testing.\n")
    
    try:
        generate_dataset()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
