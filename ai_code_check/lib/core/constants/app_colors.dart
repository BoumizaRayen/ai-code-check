import 'package:flutter/material.dart';

/// ACC Design System — Colors
class AppColors {
  AppColors._();

  // Primary palette
  static const Color primary = Color(0xFF6C63FF);
  static const Color primaryLight = Color(0xFF9D97FF);
  static const Color primaryDark = Color(0xFF4A42E8);

  // Secondary
  static const Color secondary = Color(0xFF00D9FF);
  static const Color secondaryDark = Color(0xFF00A8CC);

  // Backgrounds (Dark Mode)
  static const Color backgroundDark = Color(0xFF0A0E27);
  static const Color surfaceDark = Color(0xFF1A1E3A);
  static const Color cardDark = Color(0xFF222750);

  // Backgrounds (Light Mode)
  static const Color backgroundLight = Color(0xFFF5F7FA);
  static const Color surfaceLight = Color(0xFFFFFFFF);
  static const Color cardLight = Color(0xFFF0F2F8);

  // Verdict colors
  static const Color humanGreen = Color(0xFF00E676);
  static const Color uncertainYellow = Color(0xFFFFD740);
  static const Color aiRed = Color(0xFFFF5252);

  // Text
  static const Color textPrimaryDark = Color(0xFFE0E0E0);
  static const Color textSecondaryDark = Color(0xFF9E9E9E);
  static const Color textPrimaryLight = Color(0xFF1A1A2E);
  static const Color textSecondaryLight = Color(0xFF666680);

  // Gradients
  static const LinearGradient primaryGradient = LinearGradient(
    colors: [primary, secondary],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient darkCardGradient = LinearGradient(
    colors: [Color(0xFF1A1E3A), Color(0xFF222750)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient scoreGradient = LinearGradient(
    colors: [humanGreen, uncertainYellow, aiRed],
    stops: [0.0, 0.5, 1.0],
  );

  /// Get color based on AI score
  static Color getScoreColor(double score) {
    if (score >= 70) return aiRed;
    if (score >= 35) return uncertainYellow;
    return humanGreen;
  }

  /// Get verdict label
  static String getVerdictLabel(String verdict) {
    switch (verdict) {
      case 'ai_probable':
        return 'IA Probable';
      case 'uncertain':
        return 'Incertain';
      case 'human':
        return 'Humain';
      default:
        return 'Inconnu';
    }
  }
}
