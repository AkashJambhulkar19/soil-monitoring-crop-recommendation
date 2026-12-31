import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class DiseaseScreen extends StatefulWidget {
  const DiseaseScreen({super.key});

  @override
  State<DiseaseScreen> createState() => _DiseaseScreenState();
}

class _DiseaseScreenState extends State<DiseaseScreen> {
  String _selectedCrop = 'tomato';
  bool _hasAnalyzed = false;

  final List<String> supportedCrops = ['tomato', 'potato', 'maize', 'soybean'];

  @override
  Widget build(BuildContext context) {
    final bool isCropSupported = supportedCrops.contains(_selectedCrop);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Plant Disease Diagnostic Doctor'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Prominent Disclaimer
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
              decoration: BoxDecoration(
                color: const Color(0xFFFFF8E1),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: const Color(0xFFFFD54F), width: 1.5),
              ),
              child: const Text(
                'Advisory only. Confirm with your local KVK / plant pathologist.',
                style: TextStyle(
                  fontSize: 12.5,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFFB71C1C),
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Telemetry Rule-Based Microclimate Alert (No ML required)
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.red.shade50,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.red.shade200, width: 1.5),
              ),
              child: Row(
                children: [
                  Icon(Icons.warning_amber_rounded, color: Colors.red.shade800, size: 28),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Sensor Weather Disease Risk Warning',
                          style: TextStyle(fontWeight: FontWeight.bold, color: Colors.red.shade900, fontSize: 13.5),
                        ),
                        const SizedBox(height: 2),
                        const Text(
                          'Humidity > 85% for past 36 hrs with moderate temperature (24°C). High risk for Early Blight / Fungal Leaf Spot.',
                          style: TextStyle(fontSize: 12, height: 1.3),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 14),

            // Crop Selector
            Card(
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Select Crop for Diagnosis', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String>(
                      value: _selectedCrop,
                      decoration: const InputDecoration(labelText: 'Active Crop'),
                      items: const [
                        DropdownMenuItem(value: 'tomato', child: Text('Tomato (टमाटर) - Supported')),
                        DropdownMenuItem(value: 'potato', child: Text('Potato (आलू) - Supported')),
                        DropdownMenuItem(value: 'maize', child: Text('Maize (मक्का) - Supported')),
                        DropdownMenuItem(value: 'soybean', child: Text('Soybean (सोयाबीन) - Supported')),
                        DropdownMenuItem(value: 'wheat', child: Text('Wheat (गेहूं) - Consult KVK')),
                        DropdownMenuItem(value: 'rice', child: Text('Rice (धान) - Consult KVK')),
                      ],
                      onChanged: (val) {
                        setState(() {
                          _selectedCrop = val ?? 'tomato';
                          _hasAnalyzed = false;
                        });
                      },
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Unsupported Crop Notice if Wheat or Rice selected
            if (!isCropSupported) ...[
              Card(
                color: Colors.orange.shade50,
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    children: [
                      Icon(Icons.contact_support, color: Colors.orange.shade900, size: 40),
                      const SizedBox(height: 8),
                      Text(
                        'Leaf Vision Model Not Supported for ${_selectedCrop.toUpperCase()}',
                        style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.orange.shade900),
                        textAlign: TextAlign.center,
                      ),
                      const SizedBox(height: 6),
                      const Text(
                        'The PlantVillage dataset covers Tomato, Potato, Maize, and Soybean. For Wheat or Rice leaf symptoms, please take a physical leaf sample to your nearest Krishi Vigyan Kendra (KVK).',
                        style: TextStyle(fontSize: 13, height: 1.4),
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ),
                ),
              ),
            ] else ...[
              // Camera / Gallery Upload Box
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    children: [
                      Container(
                        height: 160,
                        width: double.infinity,
                        decoration: BoxDecoration(
                          color: Colors.grey.shade100,
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.grey.shade400, style: BorderStyle.solid),
                        ),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.add_a_photo, size: 50, color: Colors.green.shade800),
                            const SizedBox(height: 8),
                            const Text(
                              'Capture Clear Photo of Affected Leaf',
                              style: TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
                            ),
                            Text(
                              'Ensure bright natural daylight without flash reflection',
                              style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 16),
                      ElevatedButton.icon(
                        onPressed: () {
                          setState(() {
                            _hasAnalyzed = true;
                          });
                        },
                        icon: const Icon(Icons.search),
                        label: const Text('DIAGNOSE LEAF PHOTO'),
                      ),
                    ],
                  ),
                ),
              ),

              // Diagnostic Results (Confidence >= 0.6)
              if (_hasAnalyzed) ...[
                const SizedBox(height: 14),
                Card(
                  elevation: 4,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text(
                              'Tomato Early Blight',
                              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                            ),
                            Chip(
                              label: const Text('92.4% Confidence'),
                              backgroundColor: Colors.green.shade100,
                              labelStyle: TextStyle(color: Colors.green.shade900, fontWeight: FontWeight.bold),
                            ),
                          ],
                        ),
                        Text(
                          'Pathogen: Alternaria solani (Fungal Infection)',
                          style: TextStyle(fontStyle: FontStyle.italic, color: Colors.grey.shade700, fontSize: 13),
                        ),
                        const Divider(height: 20),
                        const Text(
                          'Visual Symptoms Identified:',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'Concentric brown target rings on lower foliage with chlorotic yellow surrounding margins.',
                          style: TextStyle(fontSize: 13, height: 1.3),
                        ),
                        const SizedBox(height: 12),
                        const Text(
                          'Biological / Organic Remedy:',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14, color: AppTheme.primaryGreen),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          '• Spray Neem Seed Kernel Extract (NSKE 5%) or Trichoderma viride @ 5g/liter.\n• Remove and safely burn heavily diseased lower leaves.',
                          style: TextStyle(fontSize: 13, height: 1.3),
                        ),
                        const SizedBox(height: 10),
                        const Text(
                          'Chemical Treatment (Standard Recommendation):',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14, color: Color(0xFFC62828)),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          '• Mancozeb 75 WP @ 2.5 g/liter of water OR Chlorothalonil 75 WP @ 2 g/liter.\n• Spray in early morning or late evening; repeat after 10-12 days if disease persists.',
                          style: TextStyle(fontSize: 13, height: 1.3),
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ],
          ],
        ),
      ),
    );
  }
}
