import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/farmer_profile.dart';
import '../models/plot.dart';
import '../services/unit_service.dart';
import '../theme/app_theme.dart';
import '../providers/locale_provider.dart';
import 'main_shell.dart';

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});

  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  final _formKey = GlobalKey<FormState>();

  // Profile fields (Simple non-OTP)
  final _nameController = TextEditingController(text: 'Ramesh Patil');
  final _phoneController = TextEditingController(text: '9876543210');
  String _selectedLanguage = 'en';
  String _selectedState = 'Maharashtra';
  String _selectedDistrict = 'Pune';
  final _villageController = TextEditingController(text: 'Baramati');

  // First Plot fields
  final _plotNameController = TextEditingController(text: 'Plot 1 - North Field');
  final _areaController = TextEditingController(text: '2.0');
  String _selectedUnit = 'acre';
  String _selectedSoilType = 'black';
  String _selectedIrrigation = 'borewell';
  final _previousCropController = TextEditingController(text: 'Soybean');

  final List<String> _indianStates = [
    'Maharashtra',
    'Rajasthan',
    'Uttar Pradesh',
    'Madhya Pradesh',
    'Gujarat',
    'Punjab',
    'Haryana',
    'Bihar',
    'West Bengal',
    'Karnataka',
    'Telangana',
    'Andhra Pradesh',
    'Tamil Nadu',
  ];

  @override
  Widget build(BuildContext context) {
    final double areaNum = double.tryParse(_areaController.text) ?? 1.0;
    final double convertedHa = UnitService.toHectares(
      areaNum,
      _selectedUnit,
      state: _selectedState,
    );
    final String unitExplanation = UnitService.getUnitExplanation(
      _selectedUnit,
      state: _selectedState,
    );

    return Scaffold(
      appBar: AppBar(
        title: const Text('Farmer Setup & Land Registration'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Mandatory Disclaimer Banner
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                decoration: BoxDecoration(
                  color: const Color(0xFFFFF8E1),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: const Color(0xFFFFD54F), width: 1.5),
                ),
                child: const Text(
                  'Advisory only. Confirm with your local KVK / soil testing lab.',
                  style: TextStyle(
                    fontSize: 12.5,
                    fontWeight: FontWeight.bold,
                    color: Color(0xFFB71C1C),
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Section 1: Language Selection (Large Touch Targets)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        '1. Choose Language / भाषा चुनें',
                        style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: _languageButton('English', 'en'),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: _languageButton('हिन्दी', 'hi'),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: _languageButton('मराठी', 'mr'),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),

              // Section 2: Farmer Details (Direct simple login, no OTP required)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Row(
                        children: [
                          Icon(Icons.person, color: AppTheme.primaryGreen),
                          SizedBox(width: 8),
                          Text(
                            '2. Farmer Details',
                            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _nameController,
                        decoration: const InputDecoration(labelText: 'Farmer Full Name'),
                      ),
                      const SizedBox(height: 10),
                      TextFormField(
                        controller: _phoneController,
                        keyboardType: TextInputType.phone,
                        decoration: const InputDecoration(labelText: 'Mobile Number (10 digits)'),
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String>(
                        value: _selectedState,
                        decoration: const InputDecoration(labelText: 'State'),
                        items: _indianStates
                            .map((s) => DropdownMenuItem(value: s, child: Text(s)))
                            .toList(),
                        onChanged: (val) {
                          setState(() {
                            _selectedState = val ?? 'Maharashtra';
                          });
                        },
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: TextFormField(
                              initialValue: _selectedDistrict,
                              decoration: const InputDecoration(labelText: 'District'),
                              onChanged: (val) => _selectedDistrict = val,
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: TextFormField(
                              controller: _villageController,
                              decoration: const InputDecoration(labelText: 'Village'),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),

              // Section 3: First Farm Plot Setup with Unit Selector
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Row(
                        children: [
                          Icon(Icons.landscape, color: AppTheme.primaryGreen),
                          SizedBox(width: 8),
                          Text(
                            '3. First Land Plot Registration',
                            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _plotNameController,
                        decoration: const InputDecoration(labelText: 'Plot Name (e.g. Main Farm)'),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            flex: 3,
                            child: TextFormField(
                              controller: _areaController,
                              keyboardType: const TextInputType.numberWithOptions(decimal: true),
                              decoration: const InputDecoration(labelText: 'Area Size'),
                              onChanged: (_) => setState(() {}),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            flex: 4,
                            child: DropdownButtonFormField<String>(
                              value: _selectedUnit,
                              decoration: const InputDecoration(labelText: 'Unit'),
                              items: const [
                                DropdownMenuItem(value: 'acre', child: Text('Acre (एकड़)')),
                                DropdownMenuItem(value: 'hectare', child: Text('Hectare (हेक्टेयर)')),
                                DropdownMenuItem(value: 'guntha', child: Text('Guntha (गुंठा)')),
                                DropdownMenuItem(value: 'bigha', child: Text('Bigha (बीघा)')),
                              ],
                              onChanged: (val) {
                                setState(() {
                                  _selectedUnit = val ?? 'acre';
                                });
                              },
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),

                      // Live Dynamic Land Area Conversion Feedback Card
                      Container(
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          color: Colors.green.shade50,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: Colors.green.shade300),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Standardized Area: ${convertedHa.toStringAsFixed(3)} Hectares (ha)',
                              style: TextStyle(
                                fontWeight: FontWeight.bold,
                                color: Colors.green.shade900,
                                fontSize: 13.5,
                              ),
                            ),
                            if (unitExplanation.isNotEmpty) ...[
                              const SizedBox(height: 3),
                              Text(
                                unitExplanation,
                                style: TextStyle(
                                  fontSize: 11.5,
                                  color: Colors.grey.shade800,
                                  fontStyle: FontStyle.italic,
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                      const SizedBox(height: 12),

                      DropdownButtonFormField<String>(
                        value: _selectedSoilType,
                        decoration: const InputDecoration(labelText: 'Soil Type'),
                        items: const [
                          DropdownMenuItem(value: 'black', child: Text('Black Soil (काली मिट्टी / काळी माती)')),
                          DropdownMenuItem(value: 'red', child: Text('Red Soil (लाल मिट्टी)')),
                          DropdownMenuItem(value: 'alluvial', child: Text('Alluvial Soil (जलोढ़ मिट्टी)')),
                          DropdownMenuItem(value: 'laterite', child: Text('Laterite Soil (लैटेराइट मिट्टी)')),
                          DropdownMenuItem(value: 'sandy', child: Text('Sandy / Sandy Loam (रेतीली मिट्टी)')),
                        ],
                        onChanged: (val) => setState(() => _selectedSoilType = val ?? 'black'),
                      ),
                      const SizedBox(height: 10),

                      DropdownButtonFormField<String>(
                        value: _selectedIrrigation,
                        decoration: const InputDecoration(labelText: 'Irrigation Source'),
                        items: const [
                          DropdownMenuItem(value: 'borewell', child: Text('Tube Well / Borewell')),
                          DropdownMenuItem(value: 'drip', child: Text('Drip Irrigation (ड्रिप)')),
                          DropdownMenuItem(value: 'sprinkler', child: Text('Sprinkler (स्प्रिंकलर)')),
                          DropdownMenuItem(value: 'canal', child: Text('Canal / Open Well')),
                          DropdownMenuItem(value: 'rainfed', child: Text('Rain-fed (वर्षा आधारित)')),
                        ],
                        onChanged: (val) => setState(() => _selectedIrrigation = val ?? 'borewell'),
                      ),
                      const SizedBox(height: 10),

                      TextFormField(
                        controller: _previousCropController,
                        decoration: const InputDecoration(labelText: 'Previous Season Crop (Optional)'),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 20),

              // Complete Onboarding Button (56px touch target)
              ElevatedButton.icon(
                onPressed: _saveAndEnterApp,
                icon: const Icon(Icons.check_circle, size: 26),
                label: const Text('COMPLETE REGISTRATION & OPEN APP'),
              ),
              const SizedBox(height: 16),
            ],
          ),
        ),
      ),
    );
  }

  Widget _languageButton(String title, String code) {
    final bool isSelected = _selectedLanguage == code;
    return OutlinedButton(
      style: OutlinedButton.styleFrom(
        backgroundColor: isSelected ? AppTheme.primaryGreen : Colors.white,
        foregroundColor: isSelected ? Colors.white : AppTheme.primaryGreen,
        minimumSize: const Size(0, 48),
      ),
      onPressed: () {
        setState(() {
          _selectedLanguage = code;
        });
        ref.read(localeProvider.notifier).setLocale(code);
      },
      child: Text(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13.5)),
    );
  }

  void _saveAndEnterApp() {
    Navigator.of(context).pushReplacement(
      MaterialPageRoute(builder: (_) => const MainShell()),
    );
  }
}
