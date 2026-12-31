import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/soil_reading.dart';

class SoilGridsService {
  static const String baseUrl = 'https://rest.isric.org/soilgrids/v2.0/properties/query';

  /// Fetches labelled fallback soil estimates from ISRIC SoilGrids REST API
  static Future<SoilReading> fetchEstimate({
    required double latitude,
    required double longitude,
  }) async {
    final uri = Uri.parse(
      '$baseUrl?lon=$longitude&lat=$latitude&property=phh2o&property=nitrogen&property=soc&depth=0-30cm&value=mean',
    );

    try {
      final response = await http.get(uri).timeout(const Duration(seconds: 4));
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final layers = data['properties']?['layers'] as List<dynamic>? ?? [];

        double? phVal;
        double? nVal;
        double? socVal;

        for (final layer in layers) {
          final name = layer['name'];
          final depths = layer['depths'] as List<dynamic>? ?? [];
          if (depths.isNotEmpty) {
            final mean = depths[0]['values']?['mean'];
            if (mean != null) {
              final double meanNum = (mean as num).toDouble();
              if (name == 'phh2o') {
                phVal = double.parse((meanNum / 10.0).toStringAsFixed(1));
              } else if (name == 'nitrogen') {
                nVal = double.parse(((meanNum / 100.0) * 0.45).toStringAsFixed(1));
              } else if (name == 'soc') {
                socVal = double.parse((meanNum / 100.0).toStringAsFixed(2));
              }
            }
          }
        }

        return SoilReading(
          id: 'est_${DateTime.now().millisecondsSinceEpoch}',
          source: ReadingSource.estimate,
          timestamp: DateTime.now(),
          ph: phVal ?? 6.8,
          nKgHa: nVal ?? 45.0,
          pKgHa: 22.0,
          kKgHa: 35.0,
          organicCarbonPct: socVal ?? 0.65,
        );
      }
    } catch (_) {
      // Weak connectivity fallback
    }

    // Default regional baseline estimate
    return SoilReading(
      id: 'est_fallback_${DateTime.now().millisecondsSinceEpoch}',
      source: ReadingSource.estimate,
      timestamp: DateTime.now(),
      ph: 6.8,
      nKgHa: 40.0,
      pKgHa: 20.0,
      kKgHa: 30.0,
      organicCarbonPct: 0.60,
    );
  }
}
