import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class IrrigationControlScreen extends StatefulWidget {
  final String plotName;
  final String nodeId;

  const IrrigationControlScreen({
    super.key,
    this.plotName = 'Main Plot (Wheat)',
    this.nodeId = 'NODE_ESP32_P01',
  });

  @override
  State<IrrigationControlScreen> createState() => _IrrigationControlScreenState();
}

class _IrrigationControlScreenState extends State<IrrigationControlScreen> {
  String _activeMode = 'automatic'; // 'manual', 'scheduled', 'automatic'
  bool _isPumpRunning = false;
  double _moistureThreshold = 35.0; // Lower threshold
  double _currentMoisture = 34.2;
  double _waterUsedLiters = 450.0;

  final List<Map<String, dynamic>> _actionLog = [
    {
      'time': 'Today, 08:30 AM',
      'event': 'STOP',
      'mode': 'AUTOMATIC',
      'duration': '18 mins',
      'water': '180 L',
      'reason': 'Upper hysteresis satisfied (Moisture reached 42%)',
    },
    {
      'time': 'Today, 08:12 AM',
      'event': 'START',
      'mode': 'AUTOMATIC',
      'duration': '-',
      'water': '-',
      'reason': 'Soil moisture (33.5%) dropped below threshold (35%)',
    },
    {
      'time': 'Yesterday, 05:00 PM',
      'event': 'RAIN_SKIP',
      'mode': 'AUTOMATIC',
      'duration': '-',
      'water': '0 L',
      'reason': 'Skipped: 18.5 mm rain forecast within 24h',
    },
    {
      'time': 'Yesterday, 09:15 AM',
      'event': 'STOP',
      'mode': 'MANUAL',
      'duration': '25 mins',
      'water': '250 L',
      'reason': 'Manual toggle stopped by farmer',
    },
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Irrigation Control: ${widget.plotName}'),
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

            // Live Pump Actuator Card
            Card(
              elevation: 4,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
                side: BorderSide(
                  color: _isPumpRunning ? Colors.green.shade600 : Colors.grey.shade300,
                  width: 2,
                ),
              ),
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Row(
                          children: [
                            Icon(
                              _isPumpRunning ? Icons.valve : Icons.power_settings_new,
                              size: 32,
                              color: _isPumpRunning ? Colors.green.shade700 : Colors.grey.shade700,
                            ),
                            const SizedBox(width: 12),
                            Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  _isPumpRunning ? 'VALVE OPEN (PUMPING)' : 'VALVE CLOSED (STANDBY)',
                                  style: TextStyle(
                                    fontWeight: FontWeight.bold,
                                    fontSize: 16,
                                    color: _isPumpRunning ? Colors.green.shade800 : AppTheme.textDark,
                                  ),
                                ),
                                Text(
                                  'Node: ${widget.nodeId} (Connected via RTDB)',
                                  style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
                                ),
                              ],
                            ),
                          ],
                        ),
                        Chip(
                          label: Text(_activeMode.toUpperCase()),
                          backgroundColor: AppTheme.primaryGreen.withOpacity(0.12),
                          labelStyle: const TextStyle(color: AppTheme.primaryGreen, fontWeight: FontWeight.bold),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),

                    // Manual Toggle Button (Large 56px touch target)
                    ElevatedButton.icon(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _isPumpRunning ? const Color(0xFFC62828) : AppTheme.primaryGreen,
                        minimumSize: const Size(double.infinity, 56),
                      ),
                      onPressed: () {
                        setState(() {
                          _isPumpRunning = !_isPumpRunning;
                          _actionLog.insert(0, {
                            'time': 'Just now',
                            'event': _isPumpRunning ? 'START' : 'STOP',
                            'mode': 'MANUAL',
                            'duration': _isPumpRunning ? '-' : '1 min',
                            'water': _isPumpRunning ? '-' : '10 L',
                            'reason': _isPumpRunning ? 'Manual start button tapped' : 'Manual stop button tapped',
                          });
                        });
                      },
                      icon: Icon(_isPumpRunning ? Icons.stop_circle : Icons.play_circle_fill, size: 28),
                      label: Text(
                        _isPumpRunning ? 'STOP PUMP IMMEDIATELY' : 'START PUMP (MANUAL OVERRIDE)',
                        style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 14),

            // Mode Selector Segmented Controls
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 4, vertical: 4),
              child: Text(
                'Irrigation Operating Mode',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
              ),
            ),
            Row(
              children: [
                Expanded(child: _modeOption('automatic', 'Automatic\n(Sensor-driven)', Icons.smart_toy)),
                const SizedBox(width: 8),
                Expanded(child: _modeOption('scheduled', 'Scheduled\n(Time Slots)', Icons.alarm)),
                const SizedBox(width: 8),
                Expanded(child: _modeOption('manual', 'Manual\n(Farmer Button)', Icons.touch_app)),
              ],
            ),
            const SizedBox(height: 14),

            // Mode Configuration Card (Automatic Threshold Slider)
            if (_activeMode == 'automatic') ...[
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
                            'Automatic Moisture Threshold',
                            style: TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
                          ),
                          Text(
                            '${_moistureThreshold.toInt()}%',
                            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18, color: AppTheme.primaryGreen),
                          ),
                        ],
                      ),
                      Slider(
                        value: _moistureThreshold,
                        min: 20,
                        max: 60,
                        divisions: 40,
                        activeColor: AppTheme.primaryGreen,
                        onChanged: (val) {
                          setState(() {
                            _moistureThreshold = val;
                          });
                        },
                      ),
                      Text(
                        '• The ESP32 node runs this loop autonomously even without internet.\n• Automatically skips irrigation if $\\ge 10$ mm rain is forecast.',
                        style: TextStyle(fontSize: 12, color: Colors.grey.shade700, height: 1.3),
                      ),
                    ],
                  ),
                ),
              ),
            ],

            const SizedBox(height: 14),

            // Safety Limits Card (Enforced on ESP32 & Simulator)
            Card(
              color: Colors.blueGrey.shade50,
              child: const Padding(
                padding: EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.security, color: Colors.blueGrey, size: 20),
                        SizedBox(width: 8),
                        Text(
                          'Embedded Safety Limits (Node Protected)',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14, color: Colors.blueGrey),
                        ),
                      ],
                    ),
                    SizedBox(height: 8),
                    Text(
                      '• Max Continuous Runtime: 30 minutes (automatic cut-off to prevent flooding)\n• Cooldown Period: 15 minutes wait time between consecutive cycles\n• Dry-Run Protection: Automatically trips if no water flows in pipe for 30s\n• Hardware Manual Override: Physical push button on ESP32 enclosure',
                      style: TextStyle(fontSize: 12, height: 1.35),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),

            // Timestamped Action Audit Log (Requirement F7)
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 4, vertical: 4),
              child: Text(
                'Irrigation Action Audit Log',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
              ),
            ),
            const SizedBox(height: 6),

            ..._actionLog.map((log) => _logTile(log)).toList(),
          ],
        ),
      ),
    );
  }

  Widget _modeOption(String key, String title, IconData icon) {
    final bool isSelected = _activeMode == key;
    return OutlinedButton(
      style: OutlinedButton.styleFrom(
        backgroundColor: isSelected ? AppTheme.primaryGreen : Colors.white,
        foregroundColor: isSelected ? Colors.white : AppTheme.primaryGreen,
        side: BorderSide(color: isSelected ? AppTheme.primaryGreen : Colors.grey.shade300, width: 2),
        padding: const EdgeInsets.symmetric(vertical: 12),
        minimumSize: const Size(0, 68),
      ),
      onPressed: () => setState(() => _activeMode = key),
      child: Column(
        children: [
          Icon(icon, size: 20),
          const SizedBox(height: 4),
          Text(title, textAlign: TextAlign.center, style: const TextStyle(fontSize: 11, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }

  Widget _logTile(Map<String, dynamic> log) {
    Color badgeColor = Colors.grey;
    if (log['event'] == 'START') badgeColor = Colors.green.shade800;
    if (log['event'] == 'STOP') badgeColor = Colors.red.shade800;
    if (log['event'] == 'RAIN_SKIP') badgeColor = Colors.blue.shade800;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                      decoration: BoxDecoration(
                        color: badgeColor.withOpacity(0.12),
                        borderRadius: BorderRadius.circular(6),
                      ),
                      child: Text(
                        log['event'],
                        style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: badgeColor),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Text(
                      log['time'],
                      style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
                    ),
                  ],
                ),
                Text(
                  'Mode: ${log['mode']}',
                  style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 12),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              log['reason'],
              style: TextStyle(fontSize: 13, color: Colors.grey.shade800),
            ),
            if (log['duration'] != '-') ...[
              const SizedBox(height: 4),
              Text(
                'Duration: ${log['duration']} | Water Used: ${log['water']}',
                style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: Colors.blue.shade900),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
