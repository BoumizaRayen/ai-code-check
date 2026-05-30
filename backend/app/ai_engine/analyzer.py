"""
AI-Code-Check (ACC) — Score Aggregator

Combines heuristic and ML scores into a final verdict.
"""
from typing import Dict, List, Tuple
from app.ai_engine.feature_extractor import FeatureExtractor
from app.ai_engine.heuristic_rules import HeuristicRules
from app.ai_engine.ml_classifier import MLClassifier


class ScoreAggregator:
    """
    Orchestrates the full analysis pipeline:
    1. Extract features
    2. Apply heuristic rules
    3. Run ML classifier
    4. Aggregate into final score and verdict
    """

    # Weight balance between heuristic and ML scores
    HEURISTIC_WEIGHT = 0.50
    ML_WEIGHT = 0.50

    def __init__(self):
        self.ml_classifier = MLClassifier()

    def analyze(self, code: str, language: str = "python") -> Dict:
        """
        Full analysis pipeline.

        Returns dict with:
        - score: 0-100 overall AI probability
        - verdict: human | uncertain | ai_probable
        - confidence: 0-1
        - heuristic_score: 0-100
        - ml_score: 0-100
        - features: detailed feature scores
        - suspect_patterns: list of detected patterns
        - summary: text summary
        """
        # Step 1: Extract features
        extractor = FeatureExtractor(code, language)
        features = extractor.extract_all()
        suspect_patterns = extractor.get_suspect_patterns()

        # Step 2: Heuristic analysis
        rules = HeuristicRules(features, suspect_patterns)
        heuristic_score, feature_scores = rules.evaluate()

        # Step 3: ML classification
        ml_prob, ml_confidence = self.ml_classifier.predict(features)
        ml_score = ml_prob * 100

        # Step 4: Aggregate
        if self.ml_classifier.is_available():
            final_score = (
                heuristic_score * self.HEURISTIC_WEIGHT +
                ml_score * self.ML_WEIGHT
            )
            confidence = (0.6 + ml_confidence * 0.4)
        else:
            # Without ML model, rely more on heuristics
            final_score = heuristic_score * 0.65 + ml_score * 0.35
            confidence = 0.5 + (abs(final_score - 50) / 100) * 0.35

        final_score = round(min(max(final_score, 0), 100), 1)
        confidence = round(min(max(confidence, 0), 1), 2)

        # Step 5: Determine verdict
        verdict = self._get_verdict(final_score)

        # Step 6: Generate summary
        summary = self._generate_summary(
            final_score, verdict, feature_scores, suspect_patterns, language
        )

        return {
            "score": final_score,
            "verdict": verdict,
            "confidence": confidence,
            "heuristic_score": round(heuristic_score, 1),
            "ml_score": round(ml_score, 1),
            "features": feature_scores,
            "suspect_patterns": suspect_patterns,
            "summary": summary,
        }

    def _get_verdict(self, score: float) -> str:
        """Determine verdict based on final score."""
        if score >= 60:
            return "ai_probable"
        elif score >= 40:
            return "uncertain"
        else:
            return "human"

    def _generate_summary(
        self,
        score: float,
        verdict: str,
        features: Dict,
        suspect_patterns: List[str],
        language: str,
    ) -> str:
        """Generate a human-readable summary of the analysis."""
        lang_name = {
            "python": "Python",
            "javascript": "JavaScript",
            "typescript": "TypeScript",
            "dart": "Dart",
            "java": "Java",
            "cpp": "C++",
        }.get(language, language.capitalize())

        if verdict == "ai_probable":
            intro = f"Ce fichier {lang_name} présente de nombreuses caractéristiques typiques d'un code généré par un LLM (score: {score}%)."
        elif verdict == "uncertain":
            intro = f"Ce fichier {lang_name} présente un mélange de caractéristiques humaines et IA (score: {score}%). Le résultat est incertain."
        else:
            intro = f"Ce fichier {lang_name} semble avoir été écrit par un humain (score: {score}%)."

        # Highlight top contributing features
        sorted_features = sorted(
            features.items(),
            key=lambda x: x[1]["score"],
            reverse=True,
        )
        top_features = sorted_features[:3]

        details = []
        for name, data in top_features:
            readable_name = name.replace("_", " ").capitalize()
            details.append(f"{readable_name}: {data['label']} ({data['score']}%)")

        detail_str = " | ".join(details)

        # Suspect patterns
        if suspect_patterns:
            pattern_str = f" {len(suspect_patterns)} pattern(s) suspect(s) détecté(s)."
        else:
            pattern_str = " Aucun pattern suspect détecté."

        return f"{intro} Indicateurs principaux: {detail_str}.{pattern_str}"
