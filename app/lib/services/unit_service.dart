class UnitService {
  static const double factorAcreToHa = 0.4047;
  static const double factorGunthaToHa = 0.010117;
  static const double factorHectareToHa = 1.0;

  static const Map<String, double> stateBighaFactors = {
    'rajasthan': 0.2529,
    'uttar_pradesh_west': 0.2529,
    'uttar_pradesh_east': 0.2508,
    'bihar': 0.2508,
    'madhya_pradesh': 0.2529,
    'gujarat': 0.1619,
    'west_bengal': 0.1338,
    'punjab': 0.2529,
    'haryana': 0.2529,
    'assam': 0.1338,
    'himachal_pradesh': 0.0809,
    'default': 0.2529,
  };

  static const Map<String, String> stateBighaNotes = {
    'rajasthan': '1 Pucca Bigha = 0.2529 ha (27,225 sq ft)',
    'uttar_pradesh_west': '1 Pucca Bigha = 0.2529 ha (~5/8 acre)',
    'uttar_pradesh_east': '1 Bigha = 0.2508 ha (20 Kathas)',
    'bihar': '1 Bigha = 0.2508 ha (20 Kathas)',
    'madhya_pradesh': '1 Pucca Bigha = 0.2529 ha',
    'gujarat': '1 Vigha = 0.1619 ha (16 Gunthas)',
    'west_bengal': '1 Bigha = 0.1338 ha (14,400 sq ft)',
    'punjab': '1 Pucca Bigha = 0.2529 ha (4 Kanals)',
    'haryana': '1 Pucca Bigha = 0.2529 ha (4 Kanals)',
    'assam': '1 Bigha = 0.1338 ha (5 Kathas)',
    'himachal_pradesh': '1 Bigha = 0.0809 ha (~0.2 acre)',
    'default': 'Standard Pucca Bigha = 0.2529 ha',
  };

  /// Returns the factor to convert from unit to Hectares
  static double getFactorToHectare(String unit, {String state = 'default'}) {
    final u = unit.toLowerCase().trim();
    if (u == 'hectare' || u == 'ha') return factorHectareToHa;
    if (u == 'acre' || u == 'ac') return factorAcreToHa;
    if (u == 'guntha') return factorGunthaToHa;
    if (u == 'bigha' || u == 'vigha') {
      final s = state.toLowerCase().replaceAll(' ', '_').trim();
      return stateBighaFactors[s] ?? stateBighaFactors['default']!;
    }
    return 1.0;
  }

  /// Converts any area to Hectares
  static double toHectares(double area, String unit, {String state = 'default'}) {
    final factor = getFactorToHectare(unit, state: state);
    return area * factor;
  }

  /// Converts from Hectares to target unit
  static double fromHectares(double areaHa, String targetUnit, {String state = 'default'}) {
    final factor = getFactorToHectare(targetUnit, state: state);
    if (factor == 0) return areaHa;
    return areaHa / factor;
  }

  /// User-friendly explanation string for the selected unit and state
  static String getUnitExplanation(String unit, {String state = 'default'}) {
    final u = unit.toLowerCase().trim();
    if (u == 'acre') return '1 Acre = 0.4047 Hectares';
    if (u == 'guntha') return '1 Guntha = 0.010117 Hectares (40 Gunthas = 1 Acre)';
    if (u == 'hectare') return '1 Hectare = 2.471 Acres';
    if (u == 'bigha' || u == 'vigha') {
      final s = state.toLowerCase().replaceAll(' ', '_').trim();
      return stateBighaNotes[s] ?? stateBighaNotes['default']!;
    }
    return '';
  }
}
