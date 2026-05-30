"""
AI-Code-Check (ACC) — Heuristic Rules Engine

Rule-based analysis to detect AI-generated code patterns.
Each rule returns a score between 0 (human) and 1 (AI).
"""
from typing import Dict, List, Tuple


class HeuristicRules:
    """Apply heuristic rules to extracted features."""

    def __init__(self, features: Dict[str, float], suspect_patterns: List[str]):
        self.features = features
        self.suspect_patterns = suspect_patterns

    def evaluate(self) -> Tuple[float, Dict[str, Dict]]:
        """
        Evaluate all rules.
        Returns: (overall_score, feature_scores)
        """
        rules = {
            "comment_density": self._eval_comment_density,
            "docstring_ratio": self._eval_docstring_ratio,
            "naming_consistency": self._eval_naming_consistency,
            "avg_variable_name_length": self._eval_variable_names,
            "line_length_variance": self._eval_line_variance,
            "blank_line_regularity": self._eval_blank_regularity,
            "error_handling_ratio": self._eval_error_handling,
            "import_organization": self._eval_import_org,
            "comment_quality": self._eval_comment_quality,
            "repetition_score": self._eval_repetition,
            "suspect_pattern_count": self._eval_suspect_patterns,
            "entropy": self._eval_entropy,
            "nesting_depth": self._eval_nesting,
        }

        # Weights for each rule (importance)
        weights = {
            "comment_density": 1.0,
            "docstring_ratio": 1.5,
            "naming_consistency": 1.2,
            "avg_variable_name_length": 0.8,
            "line_length_variance": 0.9,
            "blank_line_regularity": 0.7,
            "error_handling_ratio": 1.0,
            "import_organization": 0.8,
            "comment_quality": 1.3,
            "repetition_score": 0.6,
            "suspect_pattern_count": 2.0,  # Highest weight for suspect patterns
            "entropy": 0.5,
            "nesting_depth": 0.6,
        }

        feature_scores = {}
        weighted_sum = 0.0
        total_weight = 0.0

        for name, rule_func in rules.items():
            score, label = rule_func()
            raw_value = self.features.get(name, 0.0)
            feature_scores[name] = {
                "value": round(raw_value, 4),
                "score": round(score * 100, 1),
                "label": label,
            }
            weight = weights.get(name, 1.0)
            weighted_sum += score * weight
            total_weight += weight

        overall = (weighted_sum / total_weight) * 100 if total_weight > 0 else 0.0
        return round(overall, 1), feature_scores

    # ─── Individual Rule Evaluators ──────────────────────────

    def _eval_comment_density(self) -> Tuple[float, str]:
        val = self.features.get("comment_density", 0.0)
        if val > 0.25:
            return 0.9, "Très élevé (suspect IA)"
        elif val > 0.15:
            return 0.7, "Élevé"
        elif val > 0.08:
            return 0.4, "Modéré"
        elif val > 0.02:
            return 0.2, "Faible (humain typique)"
        else:
            return 0.1, "Très faible"

    def _eval_docstring_ratio(self) -> Tuple[float, str]:
        val = self.features.get("docstring_ratio", 0.0)
        if val > 0.8:
            return 0.95, "Systématique (très suspect)"
        elif val > 0.6:
            return 0.75, "Fréquent"
        elif val > 0.3:
            return 0.4, "Occasionnel"
        elif val > 0.0:
            return 0.2, "Rare (humain typique)"
        else:
            return 0.1, "Absent"

    def _eval_naming_consistency(self) -> Tuple[float, str]:
        val = self.features.get("naming_consistency", 0.5)
        if val > 0.9:
            return 0.85, "Très uniforme (suspect IA)"
        elif val > 0.75:
            return 0.6, "Uniforme"
        elif val > 0.5:
            return 0.3, "Variable (humain typique)"
        else:
            return 0.15, "Incohérent"

    def _eval_variable_names(self) -> Tuple[float, str]:
        val = self.features.get("avg_variable_name_length", 0.0)
        if val > 15:
            return 0.9, "Très long et descriptif (suspect IA)"
        elif val > 10:
            return 0.7, "Long et descriptif"
        elif val > 6:
            return 0.4, "Modéré"
        elif val > 3:
            return 0.2, "Court (humain typique)"
        else:
            return 0.1, "Très court"

    def _eval_line_variance(self) -> Tuple[float, str]:
        val = self.features.get("line_length_variance", 0.0)
        if val < 8:
            return 0.85, "Très faible variance (suspect IA)"
        elif val < 15:
            return 0.6, "Faible variance"
        elif val < 25:
            return 0.35, "Variance modérée"
        else:
            return 0.15, "Forte variance (humain typique)"

    def _eval_blank_regularity(self) -> Tuple[float, str]:
        val = self.features.get("blank_line_regularity", 0.5)
        if val > 0.8:
            return 0.8, "Très régulier (suspect IA)"
        elif val > 0.6:
            return 0.5, "Régulier"
        elif val > 0.3:
            return 0.3, "Irrégulier"
        else:
            return 0.15, "Très irrégulier (humain typique)"

    def _eval_error_handling(self) -> Tuple[float, str]:
        val = self.features.get("error_handling_ratio", 0.0)
        if val > 0.7:
            return 0.85, "Systématique (suspect IA)"
        elif val > 0.4:
            return 0.6, "Fréquent"
        elif val > 0.1:
            return 0.3, "Occasionnel"
        else:
            return 0.1, "Rare (humain typique)"

    def _eval_import_org(self) -> Tuple[float, str]:
        val = self.features.get("import_organization", 0.5)
        if val > 0.8:
            return 0.8, "Très organisé (suspect IA)"
        elif val > 0.5:
            return 0.5, "Organisé"
        elif val > 0.2:
            return 0.25, "Partiellement organisé"
        else:
            return 0.1, "Désorganisé"

    def _eval_comment_quality(self) -> Tuple[float, str]:
        val = self.features.get("comment_quality", 0.0)
        if val > 0.7:
            return 0.9, "Haute qualité en anglais (suspect IA)"
        elif val > 0.5:
            return 0.65, "Descriptif"
        elif val > 0.25:
            return 0.35, "Basique"
        else:
            return 0.1, "Minimal"

    def _eval_repetition(self) -> Tuple[float, str]:
        val = self.features.get("repetition_score", 0.0)
        if val > 0.3:
            return 0.7, "Patterns répétés (modéré)"
        elif val > 0.15:
            return 0.45, "Quelques répétitions"
        else:
            return 0.2, "Peu de répétitions"

    def _eval_suspect_patterns(self) -> Tuple[float, str]:
        count = int(self.features.get("suspect_pattern_count", 0))
        if count >= 5:
            return 0.95, f"{count} patterns suspects (très élevé)"
        elif count >= 3:
            return 0.8, f"{count} patterns suspects"
        elif count >= 1:
            return 0.5, f"{count} pattern(s) détecté(s)"
        else:
            return 0.05, "Aucun pattern suspect"

    def _eval_entropy(self) -> Tuple[float, str]:
        val = self.features.get("entropy", 0.0)
        # AI-generated code tends to have moderate, stable entropy
        if 4.0 <= val <= 5.0:
            return 0.6, "Entropie modérée (zone IA)"
        elif val < 4.0:
            return 0.3, "Entropie faible"
        else:
            return 0.35, "Entropie élevée (diversité humaine)"

    def _eval_nesting(self) -> Tuple[float, str]:
        val = self.features.get("nesting_depth", 0.0)
        if 0.5 <= val <= 1.5:
            return 0.6, "Profondeur modérée (typique IA)"
        elif val < 0.5:
            return 0.3, "Très plat"
        elif val <= 2.5:
            return 0.4, "Modérément imbriqué"
        else:
            return 0.2, "Très imbriqué (humain typique)"
