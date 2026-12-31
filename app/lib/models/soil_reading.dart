enum ReadingSource {
  manual,
  sensor,
  estimate,
}

class SoilReading {
  final String id;
  final ReadingSource source;
  final DateTime timestamp;
  final double? nKgHa;
  final double? pKgHa;
  final double? kKgHa;
  final double? ph;
  final double? ec; // dS/m
  final double? organicCarbonPct;
  final double? moisturePct;
  final double? temperatureC;

  SoilReading({
    required this.id,
    required this.source,
    required this.timestamp,
    this.nKgHa,
    this.pKgHa,
    this.kKgHa,
    this.ph,
    this.ec,
    this.organicCarbonPct,
    this.moisturePct,
    this.temperatureC,
  });

  String get sourceLabel {
    switch (source) {
      case ReadingSource.manual:
        return 'Manual Soil Test';
      case ReadingSource.sensor:
        return 'ESP32 Live Sensor';
      case ReadingSource.estimate:
        return 'SoilGrids Regional Estimate (Labelled Estimate)';
    }
  }

  Map<String, dynamic> toMap() {
    return {
      'source': source.name,
      'timestamp': timestamp.toIso8601String(),
      'nKgHa': nKgHa,
      'pKgHa': pKgHa,
      'kKgHa': kKgHa,
      'ph': ph,
      'ec': ec,
      'organicCarbonPct': organicCarbonPct,
      'moisturePct': moisturePct,
      'temperatureC': temperatureC,
    };
  }

  factory SoilReading.fromMap(Map<String, dynamic> map, String id) {
    return SoilReading(
      id: id,
      source: ReadingSource.values.firstWhere(
        (e) => e.name == map['source'],
        orElse: () => ReadingSource.manual,
      ),
      timestamp: DateTime.tryParse(map['timestamp'] ?? '') ?? DateTime.now(),
      nKgHa: (map['nKgHa'] as num?)?.toDouble(),
      pKgHa: (map['pKgHa'] as num?)?.toDouble(),
      kKgHa: (map['kKgHa'] as num?)?.toDouble(),
      ph: (map['ph'] as num?)?.toDouble(),
      ec: (map['ec'] as num?)?.toDouble(),
      organicCarbonPct: (map['organicCarbonPct'] as num?)?.toDouble(),
      moisturePct: (map['moisturePct'] as num?)?.toDouble(),
      temperatureC: (map['temperatureC'] as num?)?.toDouble(),
    );
  }
}
