class FarmerProfile {
  final String uid;
  final String name;
  final String phone;
  final String language; // 'en', 'hi', 'mr'
  final String state;
  final String district;
  final String village;
  final String preferredLandUnit; // 'acre', 'hectare', 'guntha', 'bigha'
  final DateTime createdAt;

  FarmerProfile({
    required this.uid,
    required this.name,
    required this.phone,
    this.language = 'en',
    required this.state,
    required this.district,
    required this.village,
    this.preferredLandUnit = 'acre',
    DateTime? createdAt,
  }) : createdAt = createdAt ?? DateTime.now();

  Map<String, dynamic> toMap() {
    return {
      'uid': uid,
      'name': name,
      'phone': phone,
      'language': language,
      'state': state,
      'district': district,
      'village': village,
      'preferredLandUnit': preferredLandUnit,
      'createdAt': createdAt.toIso8601String(),
    };
  }

  factory FarmerProfile.fromMap(Map<String, dynamic> map) {
    return FarmerProfile(
      uid: map['uid'] ?? 'farmer_default',
      name: map['name'] ?? '',
      phone: map['phone'] ?? '',
      language: map['language'] ?? 'en',
      state: map['state'] ?? 'Maharashtra',
      district: map['district'] ?? 'Pune',
      village: map['village'] ?? '',
      preferredLandUnit: map['preferredLandUnit'] ?? 'acre',
      createdAt: DateTime.tryParse(map['createdAt'] ?? '') ?? DateTime.now(),
    );
  }
}
