"""
AI-Code-Check (ACC) — Feature Extractor

Extracts structural, stylistic, and statistical features from source code
to determine the likelihood of AI generation.
"""
import re
import ast
import math
from typing import Dict, List, Tuple, Optional
from collections import Counter


class FeatureExtractor:
    """Extracts quantifiable features from source code."""

    def __init__(self, code: str, language: str = "python"):
        self.code = code
        self.language = language
        self.lines = code.split("\n")
        self.non_empty_lines = [l for l in self.lines if l.strip()]
        self.loc = len(self.non_empty_lines)

    def extract_all(self) -> Dict[str, float]:
        """Extract all features and return as a dict."""
        features = {}

        # Structural features
        features["comment_density"] = self._comment_density()
        features["docstring_ratio"] = self._docstring_ratio()
        features["avg_function_length"] = self._avg_function_length()
        features["function_count"] = self._function_count()
        features["class_count"] = self._class_count()
        features["nesting_depth"] = self._avg_nesting_depth()
        features["import_organization"] = self._import_organization()
        features["error_handling_ratio"] = self._error_handling_ratio()

        # Stylistic features
        features["naming_consistency"] = self._naming_consistency()
        features["avg_variable_name_length"] = self._avg_variable_name_length()
        features["line_length_variance"] = self._line_length_variance()
        features["blank_line_regularity"] = self._blank_line_regularity()
        features["comment_quality"] = self._comment_quality()

        # Statistical features
        features["entropy"] = self._text_entropy()
        features["repetition_score"] = self._repetition_score()
        features["unique_token_ratio"] = self._unique_token_ratio()

        # Suspect patterns
        features["suspect_pattern_count"] = self._suspect_pattern_count()

        return features

    def get_suspect_patterns(self) -> List[str]:
        """Identify specific patterns commonly seen in AI-generated code."""
        found = []
        code_lower = self.code.lower()

        patterns = {
            r"#\s*example\s*usage": "Commentaire '# Example usage' (typique LLM)",
            r"if\s+__name__\s*==\s*['\"]__main__['\"]": "Bloc if __name__ == '__main__' avec exemple",
            r"\"\"\"[\s\S]*?Args:[\s\S]*?Returns:[\s\S]*?\"\"\"": "Docstring Google Style (Args/Returns)",
            r"\"\"\"[\s\S]*?Parameters[\s\S]*?----------[\s\S]*?\"\"\"": "Docstring NumPy Style",
            r"#\s*todo:?\s*(implement|add|fix|update)": "Commentaire TODO générique",
            r"print\(f['\"]": "Print f-string explicatif (style didactique)",
            r"def\s+\w+\(self[^)]*\)\s*->\s*\w+\s*:": "Type hints systématiques sur méthodes",
            r"raise\s+ValueError\(['\"]": "Raise ValueError avec message descriptif",
            r"try:\s*\n\s+.+\n\s*except\s+\w+\s+as\s+e:": "Try/Except structuré (systématique)",
            r"#\s*-{3,}": "Séparateur commentaire --- (organisation LLM)",
            r"logging\.(info|debug|warning|error)\(": "Logging systématique",
            r"@(staticmethod|classmethod|property)\s*\n\s*def": "Décorateurs systématiques",
        }

        for pattern, desc in patterns.items():
            if re.search(pattern, self.code, re.IGNORECASE | re.MULTILINE):
                found.append(desc)

        # Check for overly consistent docstrings
        docstring_count = len(re.findall(r'"""[\s\S]*?"""', self.code))
        func_count = len(re.findall(r"def\s+\w+", self.code))
        if func_count > 2 and docstring_count >= func_count * 0.8:
            found.append("Docstrings présentes dans >80% des fonctions")

        # Check for alphabetically sorted imports
        import_lines = [l.strip() for l in self.lines if l.strip().startswith(("import ", "from "))]
        if len(import_lines) > 3 and import_lines == sorted(import_lines):
            found.append("Imports triés alphabétiquement")

        return found

    # ─── Structural Features ─────────────────────────────────

    def _comment_density(self) -> float:
        """Ratio of comment lines to total lines."""
        if self.loc == 0:
            return 0.0
        comment_lines = sum(1 for l in self.non_empty_lines if l.strip().startswith("#"))
        return round(comment_lines / self.loc, 4)

    def _docstring_ratio(self) -> float:
        """Ratio of functions with docstrings to total functions."""
        try:
            tree = ast.parse(self.code)
        except SyntaxError:
            return 0.0

        functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if not functions:
            return 0.0

        with_docstring = sum(
            1 for f in functions
            if f.body and isinstance(f.body[0], ast.Expr) and isinstance(f.body[0].value, (ast.Constant, ast.Str))
        )
        return round(with_docstring / len(functions), 4)

    def _avg_function_length(self) -> float:
        """Average number of lines per function."""
        try:
            tree = ast.parse(self.code)
        except SyntaxError:
            return 0.0

        functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if not functions:
            return 0.0

        lengths = []
        for f in functions:
            start = f.lineno
            end = max(getattr(n, "lineno", start) for n in ast.walk(f))
            lengths.append(end - start + 1)

        return round(sum(lengths) / len(lengths), 2)

    def _function_count(self) -> float:
        """Number of function definitions."""
        return float(len(re.findall(r"def\s+\w+", self.code)))

    def _class_count(self) -> float:
        """Number of class definitions."""
        return float(len(re.findall(r"class\s+\w+", self.code)))

    def _avg_nesting_depth(self) -> float:
        """Average indentation depth of non-empty lines."""
        if not self.non_empty_lines:
            return 0.0
        depths = []
        for line in self.non_empty_lines:
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            depth = indent // 4  # Assuming 4-space indentation
            depths.append(depth)
        return round(sum(depths) / len(depths), 2)

    def _import_organization(self) -> float:
        """Score for how organized the imports are (sorted, grouped)."""
        import_lines = [l.strip() for l in self.lines if l.strip().startswith(("import ", "from "))]
        if len(import_lines) < 2:
            return 0.5  # Not enough data

        # Check if sorted
        is_sorted = import_lines == sorted(import_lines)

        # Check if grouped (stdlib, then third-party, then local)
        has_blank_between = False
        in_imports = False
        for line in self.lines:
            stripped = line.strip()
            if stripped.startswith(("import ", "from ")):
                in_imports = True
            elif in_imports and stripped == "":
                has_blank_between = True
                break

        score = 0.0
        if is_sorted:
            score += 0.6
        if has_blank_between:
            score += 0.4
        return round(score, 2)

    def _error_handling_ratio(self) -> float:
        """Ratio of try/except blocks relative to function count."""
        func_count = len(re.findall(r"def\s+\w+", self.code))
        try_count = len(re.findall(r"\btry\s*:", self.code))
        if func_count == 0:
            return 0.0
        return round(min(try_count / func_count, 1.0), 4)

    # ─── Stylistic Features ──────────────────────────────────

    def _naming_consistency(self) -> float:
        """Check consistency of variable/function naming style."""
        # Extract identifiers
        identifiers = re.findall(r"\b([a-zA-Z_]\w{2,})\b", self.code)
        if not identifiers:
            return 0.5

        # Categorize naming styles
        snake_case = sum(1 for i in identifiers if re.match(r"^[a-z][a-z0-9_]*$", i))
        camel_case = sum(1 for i in identifiers if re.match(r"^[a-z][a-zA-Z0-9]*$", i) and any(c.isupper() for c in i))
        pascal_case = sum(1 for i in identifiers if re.match(r"^[A-Z][a-zA-Z0-9]*$", i))

        total = snake_case + camel_case + pascal_case
        if total == 0:
            return 0.5

        # Higher consistency = more likely AI
        max_style = max(snake_case, camel_case, pascal_case)
        return round(max_style / total, 4)

    def _avg_variable_name_length(self) -> float:
        """Average length of variable names."""
        # Simple extraction of assignment targets
        var_names = re.findall(r"^[ \t]*([a-z_]\w*)\s*=", self.code, re.MULTILINE)
        if not var_names:
            return 0.0
        return round(sum(len(v) for v in var_names) / len(var_names), 2)

    def _line_length_variance(self) -> float:
        """Variance in line lengths (low variance = more AI-like)."""
        if len(self.non_empty_lines) < 2:
            return 0.0
        lengths = [len(l) for l in self.non_empty_lines]
        mean = sum(lengths) / len(lengths)
        variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
        return round(math.sqrt(variance), 2)  # Standard deviation

    def _blank_line_regularity(self) -> float:
        """Measure regularity of blank line spacing."""
        gaps = []
        count_since_blank = 0
        for line in self.lines:
            if line.strip() == "":
                if count_since_blank > 0:
                    gaps.append(count_since_blank)
                count_since_blank = 0
            else:
                count_since_blank += 1

        if len(gaps) < 2:
            return 0.5

        mean_gap = sum(gaps) / len(gaps)
        variance = sum((g - mean_gap) ** 2 for g in gaps) / len(gaps)
        std_dev = math.sqrt(variance)

        # Lower std dev = more regular = more AI-like
        regularity = max(0.0, 1.0 - (std_dev / (mean_gap + 1)))
        return round(regularity, 4)

    def _comment_quality(self) -> float:
        """Assess quality/descriptiveness of comments."""
        comments = re.findall(r"#\s*(.+)", self.code)
        if not comments:
            return 0.0

        # AI comments tend to be longer and more descriptive
        avg_length = sum(len(c.strip()) for c in comments) / len(comments)

        # AI comments are often in English
        english_words = ["the", "this", "that", "and", "for", "with", "from", "not",
                         "function", "method", "class", "return", "create", "check",
                         "initialize", "handle", "process", "validate", "convert"]
        english_count = sum(
            1 for c in comments
            if any(w in c.lower() for w in english_words)
        )
        english_ratio = english_count / len(comments)

        # Combine: long + English = more AI-like
        length_score = min(avg_length / 50.0, 1.0)
        return round((length_score * 0.5 + english_ratio * 0.5), 4)

    # ─── Statistical Features ────────────────────────────────

    def _text_entropy(self) -> float:
        """Shannon entropy of the code text."""
        if not self.code:
            return 0.0
        freq = Counter(self.code)
        total = len(self.code)
        entropy = -sum(
            (count / total) * math.log2(count / total)
            for count in freq.values()
            if count > 0
        )
        return round(entropy, 4)

    def _repetition_score(self) -> float:
        """Detect repeated patterns/blocks in code."""
        if len(self.non_empty_lines) < 4:
            return 0.0

        # Check for repeated line patterns (3-line windows)
        windows = []
        for i in range(len(self.non_empty_lines) - 2):
            pattern = tuple(
                re.sub(r"\w+", "X", l.strip())
                for l in self.non_empty_lines[i:i + 3]
            )
            windows.append(pattern)

        if not windows:
            return 0.0

        counter = Counter(windows)
        repeated = sum(c - 1 for c in counter.values() if c > 1)
        return round(min(repeated / len(windows), 1.0), 4)

    def _unique_token_ratio(self) -> float:
        """Ratio of unique tokens to total tokens."""
        tokens = re.findall(r"\b\w+\b", self.code)
        if not tokens:
            return 0.0
        return round(len(set(tokens)) / len(tokens), 4)

    def _suspect_pattern_count(self) -> float:
        """Count of suspect AI patterns found."""
        return float(len(self.get_suspect_patterns()))
