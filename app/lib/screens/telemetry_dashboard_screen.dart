import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import '../theme/app_theme.dart';

class TelemetryDashboardScreen extends StatefulWidget {
  final String nodeId;
  final String plotName;

  const TelemetryDashboardScreen({
    super.key,
    this.nodeId = 'NODE_ESP32_P01',
    this.plotName = 'Main Plot (Wheat)',
  });

  @override
  State<TelemetryDashboardScreen> createState() => _TelemetryDashboardScreenState();
}

class _TelemetryDashboardScreenState extends State<TelemetryDashboardScreen> {
  bool isOnline = true;
  double currentMoisture = 34.5;
  double criticalThreshold = 35.0;
  double totalWaterLiters = 420.0;
  bool isPumpActive = false;

  // 24-hour historical moisture data points (hour, moisture %)
  final List<FlSpot> moistureHistory = const [
    FlSpot(0, 42.0),
    FlSpot(3, 40.5),
    FlSpot(6, 39.2),
    FlSpot(9, 38.0),
    FlSpot(12, 36.5),
    FlSpot(15, 35.2),
    FlSpot(18, 34.5), // Below threshold
    FlSpot(21, 38.8), // Post-irrigation rise
    FlSpot(24, 38.2),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Field Telemetry: ${widget.plotName}'),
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

            // Node Connection Heartbeat Card
            Card(
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Row(
                      children: [
                        CircleAvatar(
                          radius: 7,
                          backgroundColor: isOnline ? Colors.green : Colors.red,
                        ),
                        const SizedBox(width: 10),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Node: ${widget.nodeId}',
                              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
                            ),
                            Text(
                              isOnline ? 'Online (Last seen: 8s ago)' : 'Offline (Disconnected)',
                              style: TextStyle(
                                fontSize: 12,
                                color: isOnline ? Colors.green.shade800 : Colors.red.shade800,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                    Chip(
                      label: const Text('Firmware v1.2.0'),
                      backgroundColor: Colors.grey.shade100,
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Historical Soil Moisture Chart Card (fl_chart)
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
                          '24-Hour Soil Moisture Trend',
                          style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                        ),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                          decoration: BoxDecoration(
                            color: Colors.blue.shade50,
                            borderRadius: BorderRadius.circular(6),
                          ),
                          child: Text(
                            'Current: $currentMoisture%',
                            style: TextStyle(fontWeight: FontWeight.bold, color: Colors.blue.shade900, fontSize: 12),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Red dashed baseline indicates minimum required stage threshold (${criticalThreshold.toInt()}%).',
                      style: TextStyle(fontSize: 11.5, color: Colors.grey.shade600),
                    ),
                    const SizedBox(height: 16),

                    // fl_chart LineChart
                    SizedBox(
                      height: 200,
                      child: LineChart(
                        LineChartData(
                          minX: 0,
                          maxX: 24,
                          minY: 20,
                          maxY: 60,
                          gridData: FlGridData(
                            show: true,
                            drawVerticalLine: false,
                            horizontalInterval: 10,
                            getDrawingHorizontalLine: (value) => FlLine(
                              color: Colors.grey.shade300,
                              strokeWidth: 1,
                            ),
                          ),
                          titlesData: FlTitlesData(
                            leftTitles: AxisTitles(
                              sideTitles: SideTitles(
                                showTitles: true,
                                interval: 10,
                                reservedSize: 32,
                                getTitlesWidget: (val, _) => Text(
                                  '${val.toInt()}%',
                                  style: TextStyle(fontSize: 10, color: Colors.grey.shade600),
                                ),
                              ),
                            ),
                            bottomTitles: AxisTitles(
                              sideTitles: SideTitles(
                                showTitles: true,
                                interval: 6,
                                getTitlesWidget: (val, _) => Text(
                                  '${val.toInt()}h',
                                  style: TextStyle(fontSize: 10, color: Colors.grey.shade600),
                                ),
                              ),
                            ),
                            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                          ),
                          borderData: FlBorderData(show: false),
                          lineBarsData: [
                            // Soil Moisture Curve
                            LineChartBarData(
                              spots: moistureHistory,
                              isCurved: true,
                              color: AppTheme.primaryGreen,
                              barWidth: 3,
                              isStrokeCapRound: true,
                              dotData: const FlDotData(show: true),
                              belowBarData: BarAreaData(
                                show: true,
                                color: AppTheme.primaryGreen.withOpacity(0.12),
                              ),
                            ),
                          ],
                          extraLinesData: ExtraLinesData(
                            horizontalLines: [
                              HorizontalLine(
                                y: criticalThreshold,
                                color: Colors.red.shade700,
                                strokeWidth: 2,
                                dashArray: [6, 4],
                                label: HorizontalLineLabel(
                                  show: true,
                                  alignment: Alignment.topRight,
                                  labelResolver: (_) => 'Threshold ($criticalThreshold%)',
                                  style: TextStyle(fontSize: 10, color: Colors.red.shade700, fontWeight: FontWeight.bold),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),

            // Live Sensor Grid
            Row(
              children: [
                Expanded(child: _metricBox('Soil Temp', '24.2°C', Icons.thermostat, Colors.brown)),
                const SizedBox(width: 8),
                Expanded(child: _metricBox('Air Temp', '27.4°C', Icons.wb_sunny, Colors.orange.shade800)),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(child: _metricBox('Humidity', '62.0%', Icons.water, Colors.teal)),
                const SizedBox(width: 8),
                Expanded(child: _metricBox('Water Used', '${totalWaterLiters.toInt()} Liters', Icons.speed, Colors.blue.shade800)),
              ],
            ),
            const SizedBox(height: 14),

            // Pump Control & Safety Banner
            ElevatedButton.icon(
              style: ElevatedButton.styleFrom(
                backgroundColor: isPumpActive ? Colors.red.shade800 : AppTheme.primaryGreen,
                minimumSize: const Size(double.infinity, 56),
              ),
              onPressed: () {
                setState(() {
                  isPumpActive = !isPumpActive;
                });
              },
              icon: Icon(isPumpActive ? Icons.stop_circle : Icons.play_circle, size: 26),
              label: Text(
                isPumpActive ? 'STOP PUMP (VALVE ACTIVE)' : 'START PUMP (MANUAL OVERRIDE)',
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _metricBox(String label, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, size: 18, color: color),
                const SizedBox(width: 6),
                Text(label, style: TextStyle(fontSize: 12, color: Colors.grey.shade700)),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              value,
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.textDark),
            ),
          ],
        ),
      ),
    );
  }
}
