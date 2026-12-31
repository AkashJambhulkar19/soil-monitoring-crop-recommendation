import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../theme/app_theme.dart';

class DashboardScreen extends ConsumerStatefulWidget {
  const DashboardScreen({super.key});

  @override
  ConsumerState<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends ConsumerState<DashboardScreen> {
  bool isPumpActive = false;
  double soilMoisture = 34.2;
  double airTemp = 28.5;
  double humidity = 65.0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Kisan Advisory Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.language),
            tooltip: 'Language',
            onPressed: () => _showLanguageDialog(context),
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Prominent Advisory Disclaimer Card (Mandatory ground rule)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
              decoration: BoxDecoration(
                color: const Color(0xFFFFF8E1),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: const Color(0xFFFFD54F), width: 1.5),
              ),
              child: const Row(
                children: [
                  Icon(Icons.info_outline, color: Color(0xFFE65100), size: 22),
                  SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      'Advisory only. Confirm with your local KVK / soil testing lab.',
                      style: TextStyle(
                        fontSize: 12.5,
                        fontWeight: FontWeight.w600,
                        color: Color(0xFFB71C1C),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),

            // Active Plot Selector Card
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
                          'Plot 1: Main Field',
                          style: TextStyle(
                            fontSize: 19,
                            fontWeight: FontWeight.bold,
                            color: AppTheme.textDark,
                          ),
                        ),
                        Chip(
                          label: const Text('Wheat (CRI Stage)'),
                          backgroundColor: Colors.green.shade50,
                          labelStyle: TextStyle(
                            color: Colors.green.shade800,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Area: 2.0 Acres (0.81 Hectares) | Black Soil | Tube Well',
                      style: TextStyle(color: Colors.grey.shade700, fontSize: 13.5),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 8),

            // Live Sensor Telemetry (ESP32 Node)
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 4, vertical: 6),
              child: Text(
                'Live Field Telemetry (Node: ESP32_P01)',
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                  color: AppTheme.primaryGreen,
                ),
              ),
            ),
            Row(
              children: [
                Expanded(
                  child: _telemetryTile(
                    title: 'Soil Moisture',
                    value: '$soilMoisture%',
                    status: soilMoisture < 35 ? 'LOW (Needs Water)' : 'OPTIMAL',
                    isAlert: soilMoisture < 35,
                    icon: Icons.water_drop,
                    color: Colors.blue.shade700,
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: _telemetryTile(
                    title: 'Air Temp',
                    value: '$airTemp°C',
                    status: 'Normal',
                    isAlert: false,
                    icon: Icons.thermostat,
                    color: Colors.orange.shade800,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: _telemetryTile(
                    title: 'Humidity',
                    value: '$humidity%',
                    status: 'Normal',
                    isAlert: false,
                    icon: Icons.cloud,
                    color: Colors.teal.shade700,
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: _telemetryTile(
                    title: 'Irrigation Valve',
                    value: isPumpActive ? 'OPEN (ON)' : 'CLOSED (OFF)',
                    status: isPumpActive ? 'Auto: Safe Limit 30m' : 'Standby',
                    isAlert: isPumpActive,
                    icon: Icons.power_settings_new,
                    color: isPumpActive ? Colors.green.shade800 : Colors.grey.shade700,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),

            // Irrigation Pump Control Button (Large 56px touch target)
            ElevatedButton.icon(
              style: ElevatedButton.styleFrom(
                backgroundColor: isPumpActive ? const Color(0xFFC62828) : AppTheme.primaryGreen,
                minimumSize: const Size(double.infinity, 56),
              ),
              onPressed: () {
                setState(() {
                  isPumpActive = !isPumpActive;
                });
              },
              icon: Icon(isPumpActive ? Icons.stop_circle : Icons.play_circle_fill, size: 28),
              label: Text(
                isPumpActive ? 'STOP IRRIGATION PUMP' : 'START IRRIGATION PUMP',
                style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold),
              ),
            ),
            const SizedBox(height: 16),

            // Next Scheduled Calendar Task Card
            Card(
              color: Colors.amber.shade50,
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.calendar_month, color: Colors.amber.shade900),
                        const SizedBox(width: 8),
                        Text(
                          'Upcoming Task: First Urea Top-Dressing',
                          style: TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                            color: Colors.amber.shade900,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Quantity: 35.2 kg Urea (scaled to 0.81 ha / 2 acres)\nTiming: Crown Root Initiation stage (Day 21)',
                      style: TextStyle(fontSize: 13.5, height: 1.4),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _telemetryTile({
    required String title,
    required String value,
    required String status,
    required bool isAlert,
    required IconData icon,
    required Color color,
  }) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: color, size: 20),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    title,
                    style: TextStyle(fontSize: 12.5, color: Colors.grey.shade700),
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              value,
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: isAlert ? Colors.red.shade700 : AppTheme.textDark,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              status,
              style: TextStyle(
                fontSize: 11,
                fontWeight: FontWeight.w600,
                color: isAlert ? Colors.red.shade700 : Colors.green.shade800,
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showLanguageDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Select Language / भाषा चुनें'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ListTile(
              title: const Text('English'),
              leading: const Icon(Icons.check_circle_outline),
              onTap: () => Navigator.pop(ctx),
            ),
            ListTile(
              title: const Text('हिन्दी (Hindi)'),
              leading: const Icon(Icons.circle_outlined),
              onTap: () => Navigator.pop(ctx),
            ),
            ListTile(
              title: const Text('मराठी (Marathi)'),
              leading: const Icon(Icons.circle_outlined),
              onTap: () => Navigator.pop(ctx),
            ),
          ],
        ),
      ),
    );
  }
}
