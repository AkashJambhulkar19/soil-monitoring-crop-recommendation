import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/plot.dart';
import '../models/soil_reading.dart';

class OfflineCacheService {
  static const String keyPlots = 'cached_farmer_plots';
  static const String keySoilReadings = 'cached_soil_readings';
  static const String keyCalendarTasks = 'cached_calendar_tasks';
  static const String keyOfflineMode = 'is_offline_mode';

  /// Saves plots locally for offline access
  static Future<void> cachePlots(List<Plot> plots) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final List<Map<String, dynamic>> maps = plots.map((p) => p.toMap()).toList();
      await prefs.setString(keyPlots, json.encode(maps));
    } catch (_) {}
  }

  /// Loads plots from local offline cache
  static Future<List<Plot>> loadCachedPlots() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final str = prefs.getString(keyPlots);
      if (str != null && str.isNotEmpty) {
        final List<dynamic> list = json.decode(str);
        return list.map((item) => Plot.fromMap(item as Map<String, dynamic>, item['id'] ?? 'plot_01')).toList();
      }
    } catch (_) {}

    // Resilient fallback plot if cache is fresh
    return [
      Plot(
        id: 'plot_wheat_cached',
        name: 'Main Field (Cached)',
        areaHa: 0.8094,
        originalUnit: 'acre',
        originalArea: 2.0,
        soilType: 'black',
        irrigationSource: 'borewell',
        previousCrop: 'Soybean',
        nodeId: 'NODE_ESP32_P01',
      )
    ];
  }

  /// Loads bundled static crop knowledge base from assets (100% offline)
  static Future<Map<String, dynamic>> loadBundledCropsKnowledge() async {
    final jsonString = await rootBundle.loadString('assets/data/crops.json');
    return json.decode(jsonString);
  }

  /// Loads bundled fertilizer specifications from assets (100% offline)
  static Future<Map<String, dynamic>> loadBundledFertilizers() async {
    final jsonString = await rootBundle.loadString('assets/data/fertilizers.json');
    return json.decode(jsonString);
  }

  /// Loads bundled diseases specifications from assets (100% offline)
  static Future<Map<String, dynamic>> loadBundledDiseases() async {
    final jsonString = await rootBundle.loadString('assets/data/diseases.json');
    return json.decode(jsonString);
  }
}
