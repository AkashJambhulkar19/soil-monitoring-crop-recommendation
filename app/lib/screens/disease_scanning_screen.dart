import 'package:flutter/material.dart';

class DiseaseScanningScreen extends StatefulWidget {
  final String cropId;
  final String cropName;

  const DiseaseScanningScreen({
    super.key,
    required this.cropId,
    required this.cropName,
  });

  @override
  State<DiseaseScanningScreen> createState() => _DiseaseScanningScreenState();
}

class _DiseaseScanningScreenState extends State<DiseaseScanningScreen> {
  bool _isAnalyzing = false;
  Map<String, dynamic>? _scanResult;

  // Supported subset in PlantVillage
  final List<String> _supportedCrops = ['tomato', 'potato', 'maize', 'soybean'];

  bool get _isCropSupported => _supportedCrops.contains(widget.cropId.toLowerCase().trim());

  void _simulateScan({bool lowConfidence = false}) {
    setState(() {
      _isAnalyzing = true;
      _scanResult = null;
    });

    Future.delayed(const Duration(milliseconds: 600), () {
      if (!mounted) return;
      setState(() {
        _isAnalyzing = false;
        if (!_isCropSupported) {
          _scanResult = {
            'status': 'UNSUPPORTED_CROP',
            'message':
                'Leaf vision diagnostics are not supported for ${widget.cropName} in PlantVillage. Please consult your local KVK.',
            'disclaimer': 'Advisory only. Confirm with your local KVK / plant pathology expert.',
          };
        } else if (lowConfidence) {
          _scanResult = {
            'status': 'LOW_CONFIDENCE',
            'confidence': 0.54,
            'threshold': 0.60,
            'message': 'Unsure, consult your local KVK. Image lighting or background noise may be affecting confidence.',
            'suppress_treatments': true,
            'disclaimer': 'Advisory only. Confirm with your local KVK / plant pathology expert.',
          };
        } else {
          _scanResult = {
            'status': 'DIAGNOSED',
            'disease_name': '${widget.cropName} Early Blight',
            'confidence': 0.89,
            'threshold': 0.60,
            'pathogen': 'Alternaria solani (Fungus)',
            'symptoms': 'Dark brown to black spots with concentric rings on older leaves.',
            'organic_treatment': 'Spray Neem seed kernel extract (NSKE 5%) or Trichoderma viride @ 5g/L.',
            'chemical_treatment': 'Mancozeb 75 WP @ 2.5 g/L or Chlorothalonil 75 WP @ 2 g/L.',
            'prevention': 'Avoid overhead watering; practice 3-year crop rotation; mulch soil surface.',
            'verified': false,
            'source': 'ICAR-IIVR Extension Bulletins (Placeholder)',
            'suppress_treatments': false,
            'disclaimer': 'Advisory only. Confirm with your local KVK / plant pathology expert.',
          };
        }
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(
        title: Text('${widget.cropName} Leaf Scanner'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Crop support warning banner if Wheat/Rice
            if (!_isCropSupported) ...[
              Container(
                padding: const EdgeInsets.all(16.0),
                decoration: BoxDecoration(
                  color: Colors.amber.shade50,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.amber.shade400, width: 1.5),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.info_outline, color: Colors.amber.shade900),
                        const SizedBox(width: 8),
                        Text(
                          'Dataset Boundary Notice',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: Colors.amber.shade900,
                            fontSize: 16,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'PlantVillage dataset does NOT contain ${widget.cropName}. Leaf vision scanning is disabled for this crop. Please refer to your Krishi Vigyan Kendra (KVK).',
                      style: TextStyle(color: Colors.amber.shade900),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 16),
            ],

            // Photo Capture Area
            Container(
              height: 220,
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: Colors.grey.shade300, width: 2),
              ),
              child: Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(
                      _isCropSupported ? Icons.photo_camera : Icons.camera_alt_outlined,
                      size: 64,
                      color: _isCropSupported ? theme.primaryColor : Colors.grey,
                    ),
                    const SizedBox(height: 12),
                    Text(
                      _isCropSupported
                          ? 'Capture or select single leaf photo'
                          : 'Camera scanner gated for ${widget.cropName}',
                      style: TextStyle(
                        color: Colors.grey.shade700,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),

            // Scan Action Buttons
            if (_isCropSupported) ...[
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                      ),
                      onPressed: _isAnalyzing ? null : () => _simulateScan(lowConfidence: false),
                      icon: const Icon(Icons.search),
                      label: const Text('Diagnose Leaf'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                    ),
                    onPressed: _isAnalyzing ? null : () => _simulateScan(lowConfidence: true),
                    child: const Text('Simulate Low Conf (<0.6)'),
                  ),
                ],
              ),
            ] else ...[
              ElevatedButton.icon(
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  backgroundColor: Colors.grey.shade400,
                ),
                onPressed: () => _simulateScan(),
                icon: const Icon(Icons.info),
                label: const Text('Check Support Status'),
              ),
            ],

            if (_isAnalyzing) ...[
              const SizedBox(height: 24),
              const Center(child: CircularProgressIndicator()),
              const SizedBox(height: 8),
              const Center(child: Text('Running on-device MobileNetV2 inference...')),
            ],

            // Scan Result Card
            if (_scanResult != null) ...[
              const SizedBox(height: 20),
              _buildResultCard(_scanResult!),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildResultCard(Map<String, dynamic> result) {
    final status = result['status'] as String;

    if (status == 'UNSUPPORTED_CROP') {
      return Card(
        color: Colors.red.shade50,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.warning, color: Colors.red.shade700),
                  const SizedBox(width: 8),
                  Text(
                    'Crop Vision Not Supported',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.red.shade900),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(result['message'] as String),
              const Divider(height: 24),
              Text(
                result['disclaimer'] as String,
                style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic),
              ),
            ],
          ),
        ),
      );
    }

    if (status == 'LOW_CONFIDENCE') {
      return Card(
        color: Colors.orange.shade50,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.help_outline, color: Colors.orange.shade800),
                  const SizedBox(width: 8),
                  Text(
                    'Low Confidence (${((result['confidence'] as double) * 100).toStringAsFixed(1)}%)',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.orange.shade900),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                result['message'] as String,
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 4),
              const Text(
                'Treatments are suppressed to prevent improper chemical/organic applications.',
                style: TextStyle(fontSize: 13),
              ),
              const Divider(height: 24),
              Text(
                result['disclaimer'] as String,
                style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic),
              ),
            ],
          ),
        ),
      );
    }

    // DIAGNOSED
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    result['disease_name'] as String,
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.green),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.green.shade100,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(
                    '${((result['confidence'] as double) * 100).toStringAsFixed(0)}% Match',
                    style: TextStyle(color: Colors.green.shade900, fontWeight: FontWeight.bold),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text('Pathogen: ${result['pathogen']}', style: const TextStyle(fontStyle: FontStyle.italic)),
            const Divider(height: 20),
            const Text('Symptoms:', style: TextStyle(fontWeight: FontWeight.bold)),
            Text(result['symptoms'] as String),
            const SizedBox(height: 12),
            const Text('Organic Solution:', style: TextStyle(fontWeight: FontWeight.bold, color: Colors.green)),
            Text(result['organic_treatment'] as String),
            const SizedBox(height: 8),
            const Text('Chemical Solution:', style: TextStyle(fontWeight: FontWeight.bold, color: Colors.brown)),
            Text(result['chemical_treatment'] as String),
            const SizedBox(height: 8),
            const Text('Prevention:', style: TextStyle(fontWeight: FontWeight.bold)),
            Text(result['prevention'] as String),
            const Divider(height: 24),
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                  decoration: BoxDecoration(
                    color: Colors.amber.shade200,
                    borderRadius: BorderRadius.circular(4),
                  ),
                  child: const Text('verified: false', style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold)),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    result['disclaimer'] as String,
                    style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: Colors.red),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
