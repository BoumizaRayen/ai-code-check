"""
AI-Code-Check (ACC) — ML Model Classifier

Lightweight Random Forest classifier trained on code features
to complement the heuristic analysis.
"""
import os
import numpy as np
import joblib
from typing import Optional, Tuple, List, Dict
from pathlib import Path

# Feature order must match training
FEATURE_ORDER = [
    "comment_density",
    "docstring_ratio",
    "avg_function_length",
    "function_count",
    "class_count",
    "nesting_depth",
    "import_organization",
    "error_handling_ratio",
    "naming_consistency",
    "avg_variable_name_length",
    "line_length_variance",
    "blank_line_regularity",
    "comment_quality",
    "entropy",
    "repetition_score",
    "unique_token_ratio",
    "suspect_pattern_count",
]

MODEL_PATH = Path(__file__).parent / "model" / "acc_model.joblib"


class MLClassifier:
    """Random Forest classifier for AI code detection."""

    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the trained model if available."""
        if MODEL_PATH.exists():
            try:
                self.model = joblib.load(MODEL_PATH)
            except Exception:
                self.model = None

    def is_available(self) -> bool:
        """Check if a trained model is loaded."""
        return self.model is not None

    def predict(self, features: Dict[str, float]) -> Tuple[float, float]:
        """
        Predict AI probability from features.
        Returns: (probability, confidence)
        """
        if not self.is_available():
            return self._fallback_predict(features)

        # Build feature vector in correct order
        vector = np.array([[features.get(f, 0.0) for f in FEATURE_ORDER]])

        try:
            probabilities = self.model.predict_proba(vector)[0]
            # Assuming class 0 = human, class 1 = AI
            ai_prob = probabilities[1] if len(probabilities) > 1 else probabilities[0]
            confidence = max(probabilities)
            return float(ai_prob), float(confidence)
        except Exception:
            return self._fallback_predict(features)

    def _fallback_predict(self, features: Dict[str, float]) -> Tuple[float, float]:
        """
        Fallback prediction when no ML model is available.
        Uses a weighted combination of key features.
        """
        weights = {
            "docstring_ratio": 0.15,
            "comment_quality": 0.12,
            "naming_consistency": 0.12,
            "suspect_pattern_count": 0.18,
            "import_organization": 0.08,
            "error_handling_ratio": 0.10,
            "line_length_variance": 0.08,
            "blank_line_regularity": 0.07,
            "comment_density": 0.05,
            "avg_variable_name_length": 0.05,
        }

        score = 0.0
        for feature, weight in weights.items():
            val = features.get(feature, 0.0)

            # Normalize each feature to 0-1 range
            if feature == "suspect_pattern_count":
                normalized = min(val / 5.0, 1.0)
            elif feature == "line_length_variance":
                # Lower variance = more AI-like
                normalized = max(0.0, 1.0 - (val / 30.0))
            elif feature == "avg_variable_name_length":
                normalized = min(val / 20.0, 1.0)
            elif feature == "comment_density":
                normalized = min(val / 0.3, 1.0)
            else:
                normalized = min(val, 1.0)

            score += normalized * weight

        # Normalize to 0-1 range
        total_weight = sum(weights.values())
        probability = score / total_weight

        # Confidence is based on how extreme the score is
        confidence = abs(probability - 0.5) * 2  # 0 at 50%, 1 at 0% or 100%

        return round(probability, 4), round(0.5 + confidence * 0.3, 4)


def create_and_train_model(
    features_list: List[Dict[str, float]],
    labels: List[int],
    save: bool = True,
) -> object:
    """
    Train a Random Forest classifier on the provided features and labels.

    Args:
        features_list: List of feature dicts
        labels: List of labels (0=human, 1=AI)
        save: Whether to save the model to disk
    Returns:
        Trained model
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import cross_val_score

    # Build feature matrix
    X = np.array([
        [f.get(name, 0.0) for name in FEATURE_ORDER]
        for f in features_list
    ])
    y = np.array(labels)

    # Train Random Forest
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X, y)

    # Cross-validation
    scores = cross_val_score(model, X, y, cv=min(5, len(y)), scoring="f1")
    print(f"Cross-validation F1 scores: {scores}")
    print(f"Mean F1: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")

    # Feature importance
    importances = dict(zip(FEATURE_ORDER, model.feature_importances_))
    sorted_imp = sorted(importances.items(), key=lambda x: x[1], reverse=True)
    print("\nFeature Importance:")
    for name, imp in sorted_imp:
        print(f"  {name}: {imp:.4f}")

    # Save model
    if save:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, MODEL_PATH)
        print(f"\nModel saved to {MODEL_PATH}")

    return model
