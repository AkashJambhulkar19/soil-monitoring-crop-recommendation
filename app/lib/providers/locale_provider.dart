import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

final localeProvider = StateNotifierProvider<LocaleNotifier, Locale>((ref) {
  return LocaleNotifier();
});

class LocaleNotifier extends StateNotifier<Locale> {
  LocaleNotifier() : super(const Locale('en')) {
    _loadSavedLocale();
  }

  Future<void> _loadSavedLocale() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final langCode = prefs.getString('selected_language') ?? 'en';
      state = Locale(langCode);
    } catch (_) {
      // Default fallback
    }
  }

  Future<void> setLocale(String languageCode) async {
    if (['en', 'hi', 'mr'].contains(languageCode)) {
      state = Locale(languageCode);
      try {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('selected_language', languageCode);
      } catch (_) {}
    }
  }
}
