import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';

/// Theme mode provider using Notifier
final themeProvider =
    NotifierProvider<ThemeNotifier, ThemeMode>(ThemeNotifier.new);

class ThemeNotifier extends Notifier<ThemeMode> {
  @override
  ThemeMode build() {
    final box = Hive.box('settings_box');
    final isDark = box.get('is_dark_mode', defaultValue: true);
    return isDark ? ThemeMode.dark : ThemeMode.light;
  }

  Future<void> toggleTheme() async {
    final box = Hive.box('settings_box');
    if (state == ThemeMode.dark) {
      state = ThemeMode.light;
      await box.put('is_dark_mode', false);
    } else {
      state = ThemeMode.dark;
      await box.put('is_dark_mode', true);
    }
  }

  bool get isDark => state == ThemeMode.dark;
}
