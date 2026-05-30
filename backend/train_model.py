"""
AI-Code-Check (ACC) — ML Model Training Script

Generates a synthetic dataset and trains a Random Forest classifier
to distinguish between AI-generated and human-written code.

Usage:
    python train_model.py
"""
import os
import sys
import json
import numpy as np
from pathlib import Path

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ai_engine.feature_extractor import FeatureExtractor
from app.ai_engine.ml_classifier import FEATURE_ORDER, create_and_train_model


def extract_features_from_file(filepath: str) -> dict:
    """Extract features from a single source file."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        code = f.read()

    ext = Path(filepath).suffix.lower()
    lang_map = {".py": "python", ".js": "javascript", ".dart": "dart", ".java": "java"}
    lang = lang_map.get(ext, "python")

    extractor = FeatureExtractor(code, lang)
    return extractor.extract_all()


def scan_directory(directory: str, label: int) -> tuple:
    """Scan a directory of source files, extract features, return (features_list, labels)."""
    features_list = []
    labels = []
    
    for root, dirs, files in os.walk(directory):
        for f in files:
            if f.endswith((".py", ".js", ".ts", ".dart", ".java")):
                filepath = os.path.join(root, f)
                try:
                    features = extract_features_from_file(filepath)
                    features_list.append(features)
                    labels.append(label)
                    print(f"  [+] {filepath}")
                except Exception as e:
                    print(f"  [!] Error processing {filepath}: {e}")

    return features_list, labels


def generate_synthetic_data(n_samples: int = 200) -> tuple:
    """
    Generate synthetic feature data for training.
    This creates artificial data points mimicking the statistical
    distribution of AI-generated vs human-written code features.
    """
    np.random.seed(42)
    features_list = []
    labels = []

    half = n_samples // 2

    # AI-generated code features (higher regularity, more docstrings, etc.)
    for _ in range(half):
        f = {
            "comment_density": np.random.uniform(0.12, 0.30),
            "docstring_ratio": np.random.uniform(0.65, 1.0),
            "avg_function_length": np.random.uniform(8, 20),
            "function_count": np.random.uniform(3, 15),
            "class_count": np.random.uniform(0, 3),
            "nesting_depth": np.random.uniform(0.5, 1.8),
            "import_organization": np.random.uniform(0.6, 1.0),
            "error_handling_ratio": np.random.uniform(0.3, 0.9),
            "naming_consistency": np.random.uniform(0.75, 0.98),
            "avg_variable_name_length": np.random.uniform(8, 18),
            "line_length_variance": np.random.uniform(4, 15),
            "blank_line_regularity": np.random.uniform(0.6, 0.95),
            "comment_quality": np.random.uniform(0.5, 0.9),
            "entropy": np.random.uniform(4.0, 5.2),
            "repetition_score": np.random.uniform(0.1, 0.4),
            "unique_token_ratio": np.random.uniform(0.25, 0.45),
            "suspect_pattern_count": np.random.uniform(2, 7),
        }
        features_list.append(f)
        labels.append(1)

    # Human-written code features (more variable, less organized)
    for _ in range(half):
        f = {
            "comment_density": np.random.uniform(0.0, 0.15),
            "docstring_ratio": np.random.uniform(0.0, 0.4),
            "avg_function_length": np.random.uniform(5, 40),
            "function_count": np.random.uniform(1, 20),
            "class_count": np.random.uniform(0, 5),
            "nesting_depth": np.random.uniform(0.3, 3.0),
            "import_organization": np.random.uniform(0.0, 0.6),
            "error_handling_ratio": np.random.uniform(0.0, 0.4),
            "naming_consistency": np.random.uniform(0.4, 0.8),
            "avg_variable_name_length": np.random.uniform(2, 10),
            "line_length_variance": np.random.uniform(12, 35),
            "blank_line_regularity": np.random.uniform(0.1, 0.6),
            "comment_quality": np.random.uniform(0.0, 0.4),
            "entropy": np.random.uniform(3.5, 5.8),
            "repetition_score": np.random.uniform(0.0, 0.2),
            "unique_token_ratio": np.random.uniform(0.3, 0.6),
            "suspect_pattern_count": np.random.uniform(0, 2),
        }
        features_list.append(f)
        labels.append(0)

    return features_list, labels


def main():
    print("=" * 60)
    print("  AI-Code-Check - Model Training")
    print("=" * 60)

    all_features = []
    all_labels = []

    # Check for real data directories
    ai_dir = Path("training_data/ai_generated")
    human_dir = Path("training_data/human_written")

    if ai_dir.exists() and human_dir.exists():
        print("\n[1] Scanning real data...")
        ai_feats, ai_labels = scan_directory(str(ai_dir), label=1)
        human_feats, human_labels = scan_directory(str(human_dir), label=0)
        all_features.extend(ai_feats)
        all_features.extend(human_feats)
        all_labels.extend(ai_labels)
        all_labels.extend(human_labels)
        print(f"  Real data: {len(ai_feats)} AI + {len(human_feats)} Human")
    else:
        print("\n[1] No training_data/ directory found.")
        print("    To use real data, create:")
        print("      training_data/ai_generated/   (AI code files)")
        print("      training_data/human_written/   (Human code files)")

    # Always supplement with synthetic data
    print("\n[2] Generating synthetic training data...")
    synth_features, synth_labels = generate_synthetic_data(1000)
    all_features.extend(synth_features)
    all_labels.extend(synth_labels)
    print(f"  Synthetic data: 500 AI + 500 Human")

    print(f"\n[3] Total dataset: {len(all_features)} samples")
    print(f"    AI: {sum(all_labels)} | Human: {len(all_labels) - sum(all_labels)}")

    # Train
    print("\n[4] Training Random Forest classifier...")
    model = create_and_train_model(all_features, all_labels, save=True)

    print("\n[5] Done! Model saved to app/ai_engine/model/acc_model.joblib")
    print("=" * 60)


if __name__ == "__main__":
    main()
