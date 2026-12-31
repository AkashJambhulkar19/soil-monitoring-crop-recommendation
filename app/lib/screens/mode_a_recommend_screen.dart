import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class ModeARecommendScreen extends StatefulWidget {
  const ModeARecommendScreen({super.key});

  @override
  State<ModeARecommendScreen> createState() => _ModeARecommendScreenState();
}

class _ModeARecommendScreenState extends State<ModeARecommendScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nController = TextEditingController(text: '40');
  final _pController = TextEditingController(text: '25');
  final _kController = TextEditingController(text: '30');
  final _phController = TextEditingController(text: '6.8');
  final _rainfallController = TextEditingController(text: '500');

  String _season = 'rabi';
  bool _hasPredicted = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Mode A: What Should I Grow?'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Disclaimer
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
            const SizedBox(height: 14),

            // Form Card
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Soil & Climate Parameters',
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                      ),
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            child: TextFormField(
                              controller: _nController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(labelText: 'Nitrogen (N) kg/ha'),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: TextFormField(
                              controller: _pController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(labelText: 'Phosphorus (P) kg/ha'),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: TextFormField(
                              controller: _kController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(labelText: 'Potassium (K) kg/ha'),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: TextFormField(
                              controller: _phController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(labelText: 'Soil pH'),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: TextFormField(
                              controller: _rainfallController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(labelText: 'Rainfall (mm)'),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: DropdownButtonFormField<String>(
                              value: _season,
                              decoration: const InputDecoration(labelText: 'Target Season'),
                              items: const [
                                DropdownMenuItem(value: 'rabi', child: Text('Rabi (Winter)')),
                                DropdownMenuItem(value: 'kharif', child: Text('Kharif (Monsoon)')),
                                DropdownMenuItem(value: 'zaid', child: Text('Zaid (Summer)')),
                              ],
                              onChanged: (val) => setState(() => _season = val ?? 'rabi'),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      ElevatedButton.icon(
                        onPressed: () {
                          setState(() {
                            _hasPredicted = true;
                          });
                        },
                        icon: const Icon(Icons.psychology, size: 24),
                        label: const Text('RECOMMEND BEST CROPS'),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 14),

            // Results Section
            if (_hasPredicted) ...[
              const Text(
                'Top Recommended Crops',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.primaryGreen),
              ),
              const SizedBox(height: 8),
              _cropResultCard(
                rank: '1',
                cropName: 'Wheat (गेहूं / गहू)',
                score: '96% Match',
                reason: 'Optimal match for Rabi season; current pH (6.8) and temperature profile are ideal.',
                badgeColor: Colors.green.shade800,
              ),
              _cropResultCard(
                rank: '2',
                cropName: 'Potato (आलू / बटाटा)',
                score: '88% Match',
                reason: 'Cool weather and well-drained loam soil condition suit high-yield tuber bulking.',
                badgeColor: Colors.blue.shade800,
              ),
              _cropResultCard(
                rank: '3',
                cropName: 'Maize (मक्का / मका)',
                score: '79% Match',
                reason: 'Moderate fertility requirement with stable grain yield in irrigated Rabi cultivation.',
                badgeColor: Colors.orange.shade800,
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _cropResultCard({
    required String rank,
    required String cropName,
    required String score,
    required String reason,
    required Color badgeColor,
  }) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    CircleAvatar(
                      radius: 14,
                      backgroundColor: badgeColor,
                      child: Text(rank, style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
                    ),
                    const SizedBox(width: 10),
                    Text(
                      cropName,
                      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold),
                    ),
                  ],
                ),
                Chip(
                  label: Text(score),
                  backgroundColor: badgeColor.withOpacity(0.12),
                  labelStyle: TextStyle(color: badgeColor, fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              reason,
              style: TextStyle(fontSize: 13.5, color: Colors.grey.shade800, height: 1.3),
            ),
          ],
        ),
      ),
    );
  }
}
