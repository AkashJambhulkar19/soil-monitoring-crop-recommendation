import 'package:flutter/material.dart';
import '../models/soil_reading.dart';
import '../services/soilgrids_service.dart';
import '../theme/app_theme.dart';

class SoilInputScreen extends StatefulWidget {
  final String plotId;
  final String plotName;

  const SoilInputScreen({
    super.key,
    required this.plotId,
    required this.plotName,
  });

  @override
  State<SoilInputScreen> createState() => _SoilInputScreenState();
}

class _SoilInputScreenState extends State<SoilInputScreen> {
  final _nController = TextEditingController(text: '40.0');
  final _pController = TextEditingController(text: '20.0');
  final _kController = TextEditingController(text: '30.0');
  final _phController = TextEditingController(text: '6.8');
  final _ecController = TextEditingController(text: '0.45');
  final _ocController = TextEditingController(text: '0.55');

  ReadingSource _currentSource = ReadingSource.manual;
  bool _isLoadingEstimate = false;

  final List<SoilReading> _readingsHistory = [
    SoilReading(
      id: 'sr_01',
      source: ReadingSource.manual,
      timestamp: DateTime.now().subtract(const Duration(days: 3)),
      nKgHa: 40.0,
      pKgHa: 20.0,
      kKgHa: 30.0,
      ph: 6.8,
      ec: 0.45,
      organicCarbonPct: 0.55,
    ),
    SoilReading(
      id: 'sr_02',
      source: ReadingSource.sensor,
      timestamp: DateTime.now().subtract(const Duration(hours: 2)),
      moisturePct: 34.2,
      temperatureC: 26.5,
      ph: 6.8,
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Soil Data: ${widget.plotName}'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(14),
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
            const SizedBox(height: 12),

            // SoilGrids Fallback Action Card
            Card(
              color: Colors.blue.shade50,
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.public, color: Colors.blue.shade800),
                        const SizedBox(width: 8),
                        Text(
                          'No Recent Lab Test? Use Regional Estimate',
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.bold,
                            color: Colors.blue.shade900,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Fetches estimates from ISRIC SoilGrids REST API based on GPS coordinates. All values will be clearly marked "(Estimated)".',
                      style: TextStyle(fontSize: 12.5, height: 1.3),
                    ),
                    const SizedBox(height: 10),
                    OutlinedButton.icon(
                      style: OutlinedButton.styleFrom(
                        backgroundColor: Colors.white,
                        minimumSize: const Size(double.infinity, 44),
                      ),
                      onPressed: _isLoadingEstimate ? null : _fetchSoilGridsEstimate,
                      icon: _isLoadingEstimate
                          ? const SizedBox(
                              width: 18,
                              height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.download, size: 20),
                      label: Text(
                        _isLoadingEstimate
                            ? 'FETCHING REGIONAL ESTIMATE...'
                            : 'FETCH SOILGRIDS ESTIMATE (LABELLED)',
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Manual Soil Health Card Entry
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Text(
                          'Soil Health Card Parameters',
                          style: TextStyle(fontSize: 16.5, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                        ),
                        _sourceBadge(_currentSource),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _nController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(labelText: 'Available N (kg/ha)'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: _pController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(labelText: 'Available P (kg/ha)'),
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
                            decoration: const InputDecoration(labelText: 'Available K (kg/ha)'),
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
                            controller: _ecController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(labelText: 'EC (dS/m)'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: _ocController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(labelText: 'Organic Carbon (%)'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    ElevatedButton.icon(
                      onPressed: _saveManualReading,
                      icon: const Icon(Icons.save),
                      label: const Text('SAVE SOIL TEST READING'),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),

            // Soil History List with Source and Timestamp (Requirement F2)
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 4, vertical: 4),
              child: Text(
                'Historical Readings for this Plot',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
              ),
            ),
            const SizedBox(height: 6),

            ..._readingsHistory.map((reading) => _historyCard(reading)).toList(),
          ],
        ),
      ),
    );
  }

  Widget _sourceBadge(ReadingSource source) {
    Color bg;
    Color text;
    String label;

    switch (source) {
      case ReadingSource.manual:
        bg = Colors.green.shade100;
        text = Colors.green.shade900;
        label = 'MANUAL TEST';
        break;
      case ReadingSource.sensor:
        bg = Colors.purple.shade100;
        text = Colors.purple.shade900;
        label = 'ESP32 SENSOR';
        break;
      case ReadingSource.estimate:
        bg = Colors.amber.shade200;
        text = Colors.brown.shade900;
        label = 'ESTIMATED (SOILGRIDS)';
        break;
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Text(
        label,
        style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: text),
      ),
    );
  }

  Widget _historyCard(SoilReading reading) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                _sourceBadge(reading.source),
                Text(
                  reading.timestamp.toLocal().toString().split('.')[0],
                  style: TextStyle(fontSize: 11.5, color: Colors.grey.shade600),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              'N: ${reading.nKgHa ?? '-'} kg/ha | P: ${reading.pKgHa ?? '-'} kg/ha | K: ${reading.kKgHa ?? '-'} kg/ha | pH: ${reading.ph ?? '-'}',
              style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
            ),
            if (reading.moisturePct != null) ...[
              const SizedBox(height: 4),
              Text(
                'Live Telemetry: Moisture: ${reading.moisturePct}% | Temp: ${reading.temperatureC}°C',
                style: TextStyle(fontSize: 12, color: Colors.blue.shade900),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Future<void> _fetchSoilGridsEstimate() async {
    setState(() => _isLoadingEstimate = true);
    final estimate = await SoilGridsService.fetchEstimate(
      latitude: 18.5204, // Default regional coordinates (Pune)
      longitude: 73.8567,
    );

    setState(() {
      _isLoadingEstimate = false;
      _currentSource = ReadingSource.estimate;
      _nController.text = estimate.nKgHa?.toString() ?? '40.0';
      _pController.text = estimate.pKgHa?.toString() ?? '20.0';
      _kController.text = estimate.kKgHa?.toString() ?? '30.0';
      _phController.text = estimate.ph?.toString() ?? '6.8';
      _ocController.text = estimate.organicCarbonPct?.toString() ?? '0.60';
      _readingsHistory.insert(0, estimate);
    });

    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Applied ISRIC SoilGrids estimate labelled as "ESTIMATED".'),
        backgroundColor: Colors.amber,
      ),
    );
  }

  void _saveManualReading() {
    final reading = SoilReading(
      id: 'sr_${DateTime.now().millisecondsSinceEpoch}',
      source: ReadingSource.manual,
      timestamp: DateTime.now(),
      nKgHa: double.tryParse(_nController.text),
      pKgHa: double.tryParse(_pController.text),
      kKgHa: double.tryParse(_kController.text),
      ph: double.tryParse(_phController.text),
      ec: double.tryParse(_ecController.text),
      organicCarbonPct: double.tryParse(_ocController.text),
    );

    setState(() {
      _currentSource = ReadingSource.manual;
      _readingsHistory.insert(0, reading);
    });

    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Manual Soil Health Card reading saved successfully.'),
        backgroundColor: AppTheme.primaryGreen,
      ),
    );
  }
}
