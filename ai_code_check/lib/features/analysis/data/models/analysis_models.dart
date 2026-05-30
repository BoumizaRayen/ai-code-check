/// Feature detail from analysis
class FeatureDetail {
  final double value;
  final double score;
  final String label;

  FeatureDetail({
    required this.value,
    required this.score,
    required this.label,
  });

  factory FeatureDetail.fromJson(Map<String, dynamic> json) {
    return FeatureDetail(
      value: (json['value'] as num).toDouble(),
      score: (json['score'] as num).toDouble(),
      label: json['label'],
    );
  }
}

/// Analysis result model
class AnalysisResult {
  final int id;
  final String filename;
  final String language;
  final int linesOfCode;
  final int fileSize;
  final double score;
  final String verdict;
  final double confidence;
  final double heuristicScore;
  final double mlScore;
  final Map<String, FeatureDetail> features;
  final List<String> suspectPatterns;
  final String summary;
  final DateTime analyzedAt;

  AnalysisResult({
    required this.id,
    required this.filename,
    required this.language,
    required this.linesOfCode,
    required this.fileSize,
    required this.score,
    required this.verdict,
    required this.confidence,
    required this.heuristicScore,
    required this.mlScore,
    required this.features,
    required this.suspectPatterns,
    required this.summary,
    required this.analyzedAt,
  });

  factory AnalysisResult.fromJson(Map<String, dynamic> json) {
    final featuresMap = <String, FeatureDetail>{};
    if (json['features'] != null) {
      (json['features'] as Map<String, dynamic>).forEach((key, value) {
        featuresMap[key] = FeatureDetail.fromJson(value);
      });
    }

    return AnalysisResult(
      id: json['id'],
      filename: json['filename'],
      language: json['language'],
      linesOfCode: json['lines_of_code'] ?? 0,
      fileSize: json['file_size'] ?? 0,
      score: (json['score'] as num).toDouble(),
      verdict: json['verdict'],
      confidence: (json['confidence'] as num).toDouble(),
      heuristicScore: (json['heuristic_score'] as num).toDouble(),
      mlScore: (json['ml_score'] as num).toDouble(),
      features: featuresMap,
      suspectPatterns: List<String>.from(json['suspect_patterns'] ?? []),
      summary: json['summary'] ?? '',
      analyzedAt: DateTime.parse(json['analyzed_at']),
    );
  }
}

/// Analysis list item (for history)
class AnalysisListItem {
  final int id;
  final String filename;
  final String language;
  final int linesOfCode;
  final double score;
  final String verdict;
  final double confidence;
  final DateTime analyzedAt;

  AnalysisListItem({
    required this.id,
    required this.filename,
    required this.language,
    required this.linesOfCode,
    required this.score,
    required this.verdict,
    required this.confidence,
    required this.analyzedAt,
  });

  factory AnalysisListItem.fromJson(Map<String, dynamic> json) {
    return AnalysisListItem(
      id: json['id'],
      filename: json['filename'],
      language: json['language'],
      linesOfCode: json['lines_of_code'] ?? 0,
      score: (json['score'] as num).toDouble(),
      verdict: json['verdict'],
      confidence: (json['confidence'] as num).toDouble(),
      analyzedAt: DateTime.parse(json['analyzed_at']),
    );
  }
}

/// Stats model
class StatsModel {
  final int totalAnalyses;
  final double averageScore;
  final int humanCount;
  final int uncertainCount;
  final int aiCount;
  final Map<String, int> languagesAnalyzed;

  StatsModel({
    required this.totalAnalyses,
    required this.averageScore,
    required this.humanCount,
    required this.uncertainCount,
    required this.aiCount,
    required this.languagesAnalyzed,
  });

  factory StatsModel.fromJson(Map<String, dynamic> json) {
    return StatsModel(
      totalAnalyses: json['total_analyses'] ?? 0,
      averageScore: (json['average_score'] as num?)?.toDouble() ?? 0.0,
      humanCount: json['human_count'] ?? 0,
      uncertainCount: json['uncertain_count'] ?? 0,
      aiCount: json['ai_count'] ?? 0,
      languagesAnalyzed: Map<String, int>.from(json['languages_analyzed'] ?? {}),
    );
  }
}
