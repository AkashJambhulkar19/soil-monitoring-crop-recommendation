class Plot {
  final String id;
  final String name;
  final double areaHa;
  final String originalUnit;
  final double originalArea;
  final String soilType; // black, red, alluvial, laterite, sandy, other
  final String irrigationSource; // drip, sprinkler, flood, canal, borewell, rainfed
  final String? previousCrop;
  final String? nodeId; // Paired ESP32 node ID
  final double? latitude;
  final double? longitude;

  Plot({
    required this.id,
    required this.name,
    required this.areaHa,
    required this.originalUnit,
    required this.originalArea,
    required this.soilType,
    required this.irrigationSource,
    this.previousCrop,
    this.nodeId,
    this.latitude,
    this.longitude,
  });

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'name': name,
      'areaHa': areaHa,
      'originalUnit': originalUnit,
      'originalArea': originalArea,
      'soilType': soilType,
      'irrigationSource': irrigationSource,
      'previousCrop': previousCrop,
      'nodeId': nodeId,
      'latitude': latitude,
      'longitude': longitude,
    };
  }

  factory Plot.fromMap(Map<String, dynamic> map, String id) {
    return Plot(
      id: id,
      name: map['name'] ?? 'Plot 1',
      areaHa: (map['areaHa'] as num?)?.toDouble() ?? 1.0,
      originalUnit: map['originalUnit'] ?? 'acre',
      originalArea: (map['originalArea'] as num?)?.toDouble() ?? 1.0,
      soilType: map['soilType'] ?? 'black',
      irrigationSource: map['irrigationSource'] ?? 'borewell',
      previousCrop: map['previousCrop'],
      nodeId: map['nodeId'],
      latitude: (map['latitude'] as num?)?.toDouble(),
      longitude: (map['longitude'] as num?)?.toDouble(),
    );
  }
}
