import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class ModeCMonitoringScreen extends StatefulWidget {
  final String plotName;
  final String cropName;
  final int daysAfterSowing;

  const ModeCMonitoringScreen({
    super.key,
    this.plotName = 'Main Plot (Wheat)',
    this.cropName = 'Wheat (HD-2967)',
    this.daysAfterSowing = 22,
  });

  @override
  State<ModeCMonitoringScreen> createState() => _ModeCMonitoringScreenState();
}

class _ModeCMonitoringScreenState extends State<ModeCMonitoringScreen> {
  late int _das;
  double _currentMoisture = 34.5;
  double _stageRequiredMoisture = 40.0;
  double _airTemp = 23.5;

  final List<Map<String, dynamic>> _farmerLogs = [
    {
      'date': 'Yesterday, 10:00 AM',
      'type': 'FERTILIZER',
      'title': 'Basal Fertilizer Completed',
      'detail': 'Applied 70.4 kg DAP + 13.5 kg MOP at sowing furrow.',
    },
    {
      'date': '3 days ago',
      'type': 'OBSERVATION',
      'title': 'Germination Inspection',
      'detail': 'Good uniform emergence observed across all rows (>90% emergence).',
    },
  ];

  @override
  void initState() {
    super.initState();
    _das = widget.daysAfterSowing;
  }

  @override
  Widget build(BuildContext context) {
    const int totalSeasonDays = 125;
    final double stageProgress = (_das / totalSeasonDays).clamp(0.0, 1.0);

    return Scaffold(
      appBar: AppBar(
        title: Text('Mode C: ${widget.cropName} Monitoring'),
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

            // Growth Stage Progress Tracker Card
            Card(
              elevation: 3,
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          'Day $_das after sowing',
                          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.primaryGreen),
                        ),
                        Chip(
                          label: const Text('CRI Stage (Crown Root)'),
                          backgroundColor: Colors.green.shade50,
                          labelStyle: TextStyle(color: Colors.green.shade900, fontWeight: FontWeight.bold),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: LinearProgressIndicator(
                        value: stageProgress,
                        minHeight: 12,
                        backgroundColor: Colors.grey.shade200,
                        valueColor: const AlwaysStoppedAnimation<Color>(AppTheme.primaryGreen),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Text('Sowing (Day 0)', style: TextStyle(fontSize: 11.5, color: Colors.grey)),
                        Text('${(stageProgress * 100).toInt()}% Season Complete', style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold)),
                        const Text('Harvest (Day 125)', style: TextStyle(fontSize: 11.5, color: Colors.grey)),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Active Alerts & Actions (Requirement F6)
            Card(
              color: Colors.amber.shade50,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(14),
                side: BorderSide(color: Colors.amber.shade400, width: 1.5),
              ),
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.notification_important, color: Colors.amber.shade900, size: 24),
                        const SizedBox(width: 8),
                        Text(
                          'Active Stage Actions (CRI Stage)',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: Colors.amber.shade900),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      '• Soil moisture (34.5%) is below Crown Root Initiation threshold (40%). Apply first irrigation.\n• First Urea top-dressing due (35.2 kg) immediately following irrigation.',
                      style: TextStyle(fontSize: 13, height: 1.4),
                    ),
                    const SizedBox(height: 12),
                    ElevatedButton.icon(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppTheme.primaryGreen,
                        minimumSize: const Size(double.infinity, 48),
                      ),
                      onPressed: () {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(content: Text('Starting irrigation cycle for Crown Root Initiation...')),
                        );
                      },
                      icon: const Icon(Icons.water_drop),
                      label: const Text('EXECUTE CRI IRRIGATION NOW'),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // In-Season Live Telemetry vs Stage Optimum
            Row(
              children: [
                Expanded(
                  child: _stageComparisonBox(
                    title: 'Soil Moisture',
                    current: '$_currentMoisture%',
                    target: 'Min ${_stageRequiredMoisture.toInt()}%',
                    status: 'DEFICIT',
                    statusColor: Colors.red.shade700,
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: _stageComparisonBox(
                    title: 'Air Temperature',
                    current: '$_airTemp°C',
                    target: '15° - 25°C',
                    status: 'OPTIMAL',
                    statusColor: Colors.green.shade800,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),

            // Farmer Activity Log Section
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'Farmer Activity & Field Log',
                  style: TextStyle(fontSize: 16.5, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                ),
                OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(minimumSize: const Size(120, 38)),
                  onPressed: _showAddLogDialog,
                  icon: const Icon(Icons.add, size: 18),
                  label: const Text('Add Log', style: TextStyle(fontSize: 13)),
                ),
              ],
            ),
            const SizedBox(height: 8),

            ..._farmerLogs.map((log) => _logCard(log)).toList(),
          ],
        ),
      ),
    );
  }

  Widget _stageComparisonBox({
    required String title,
    required String current,
    required String target,
    required String status,
    required Color statusColor,
  }) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: TextStyle(fontSize: 12, color: Colors.grey.shade700)),
            const SizedBox(height: 6),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(current, style: const TextStyle(fontSize: 19, fontWeight: FontWeight.bold, color: AppTheme.textDark)),
                Text(status, style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: statusColor)),
              ],
            ),
            const SizedBox(height: 2),
            Text('Optimum: $target', style: TextStyle(fontSize: 11.5, color: Colors.grey.shade600)),
          ],
        ),
      ),
    );
  }

  Widget _logCard(Map<String, dynamic> log) {
    Color badgeColor = Colors.green;
    IconData icon = Icons.check;
    if (log['type'] == 'FERTILIZER') {
      badgeColor = Colors.orange.shade800;
      icon = Icons.science;
    } else if (log['type'] == 'OBSERVATION') {
      badgeColor = Colors.blue.shade800;
      icon = Icons.visibility;
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            CircleAvatar(
              radius: 18,
              backgroundColor: badgeColor.withOpacity(0.12),
              child: Icon(icon, color: badgeColor, size: 20),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(log['title'], style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
                      Text(log['date'], style: TextStyle(fontSize: 11, color: Colors.grey.shade600)),
                    ],
                  ),
                  const SizedBox(height: 4),
                  Text(log['detail'], style: TextStyle(fontSize: 12.5, color: Colors.grey.shade800)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showAddLogDialog() {
    final noteCtrl = TextEditingController();
    String logType = 'FERTILIZER';

    showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (context, setModalState) => AlertDialog(
          title: const Text('Add Field Log Entry'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              DropdownButtonFormField<String>(
                value: logType,
                decoration: const InputDecoration(labelText: 'Entry Type'),
                items: const [
                  DropdownMenuItem(value: 'FERTILIZER', child: Text('Fertilizer Applied')),
                  DropdownMenuItem(value: 'IRRIGATION', child: Text('Irrigation Applied')),
                  DropdownMenuItem(value: 'OBSERVATION', child: Text('Pest / Crop Observation')),
                  DropdownMenuItem(value: 'HARVEST', child: Text('Final Harvest Yield')),
                ],
                onChanged: (val) => setModalState(() => logType = val ?? 'FERTILIZER'),
              ),
              const SizedBox(height: 10),
              TextField(
                controller: noteCtrl,
                maxLines: 3,
                decoration: const InputDecoration(labelText: 'Notes / Quantities'),
              ),
            ],
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
            ElevatedButton(
              onPressed: () {
                setState(() {
                  _farmerLogs.insert(0, {
                    'date': 'Just now',
                    'type': logType,
                    'title': 'New $logType Record',
                    'detail': noteCtrl.text.isNotEmpty ? noteCtrl.text : 'Recorded by farmer',
                  });
                });
                Navigator.pop(ctx);
              },
              child: const Text('Save Entry'),
            ),
          ],
        ),
      ),
    );
  }
}
