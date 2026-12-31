import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class CalendarScreen extends StatefulWidget {
  const CalendarScreen({super.key});

  @override
  State<CalendarScreen> createState() => _CalendarScreenState();
}

class _CalendarScreenState extends State<CalendarScreen> {
  final List<Map<String, dynamic>> _tasks = [
    {
      'title': 'Basal Fertilizer Application',
      'dueDate': '2026-11-01',
      'stage': 'Sowing (Day 0)',
      'description': 'Full DAP (70.4 kg) + Full MOP (13.5 kg) + 50% Urea (70.4 kg)',
      'status': 'completed',
      'changedFrom': null,
      'changeReason': null,
    },
    {
      'title': 'First Scheduled Irrigation (CRI Stage)',
      'dueDate': '2026-11-23',
      'stage': 'Crown Root Initiation (Day 21)',
      'description': 'Critical irrigation for root elongation. Required depth: 50mm.',
      'status': 'postponed',
      'changedFrom': '2026-11-21',
      'changeReason': 'Irrigation moved to Thursday: 22 mm rain forecast on Wednesday.',
    },
    {
      'title': 'First Urea Top Dressing',
      'dueDate': '2026-11-24',
      'stage': 'CRI Stage (Day 22)',
      'description': 'Apply 35.2 kg Urea broadcasted immediately after field reaches moisture capacity.',
      'status': 'pending',
      'changedFrom': null,
      'changeReason': null,
    },
    {
      'title': 'Broadleaf Weeding & Pest Inspection',
      'dueDate': '2026-12-05',
      'stage': 'Early Tillering (Day 35)',
      'description': 'Inspect for weeds and check leaf undersides for aphid/rust early signs.',
      'status': 'pending',
      'changedFrom': null,
      'changeReason': null,
    },
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Smart Crop Calendar & Alerts'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(12),
        children: [
          // Dynamic Weather Sync Banner
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Colors.blue.shade50,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.blue.shade200, width: 1.5),
            ),
            child: Row(
              children: [
                Icon(Icons.cloud_sync, color: Colors.blue.shade800, size: 28),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Weather Auto-Sync Active (Open-Meteo)',
                        style: TextStyle(fontWeight: FontWeight.bold, color: Colors.blue.shade900, fontSize: 14),
                      ),
                      const SizedBox(height: 2),
                      const Text(
                        'Dynamic rescheduling checks forecasts every 3 hours and updates reminders offline.',
                        style: TextStyle(fontSize: 12, height: 1.3),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),

          const Padding(
            padding: EdgeInsets.symmetric(horizontal: 4, vertical: 4),
            child: Text(
              'Season Timeline (Wheat - 2.0 Acres)',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppTheme.textDark),
            ),
          ),
          const SizedBox(height: 6),

          ..._tasks.map((task) => _taskCard(task)).toList(),
        ],
      ),
    );
  }

  Widget _taskCard(Map<String, dynamic> task) {
    final bool isCompleted = task['status'] == 'completed';
    final bool isPostponed = task['status'] == 'postponed';

    return Card(
      elevation: isCompleted ? 1 : 3,
      color: isCompleted ? Colors.grey.shade50 : Colors.white,
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Checkbox(
                  value: isCompleted,
                  activeColor: AppTheme.primaryGreen,
                  onChanged: (val) {
                    setState(() {
                      task['status'] = (val ?? false) ? 'completed' : 'pending';
                    });
                  },
                ),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        task['title'],
                        style: TextStyle(
                          fontSize: 15.5,
                          fontWeight: FontWeight.bold,
                          decoration: isCompleted ? TextDecoration.lineThrough : null,
                          color: isCompleted ? Colors.grey : AppTheme.textDark,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        'Due: ${task['dueDate']} (${task['stage']})',
                        style: TextStyle(fontSize: 12.5, color: Colors.grey.shade700, fontWeight: FontWeight.w500),
                      ),
                    ],
                  ),
                ),
                if (isPostponed)
                  Chip(
                    label: const Text('Rescheduled'),
                    backgroundColor: Colors.orange.shade100,
                    labelStyle: TextStyle(color: Colors.orange.shade900, fontSize: 11, fontWeight: FontWeight.bold),
                  ),
              ],
            ),
            if (task['changeReason'] != null) ...[
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: Colors.amber.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.amber.shade300),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.info, color: Colors.orange, size: 18),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text(
                        task['changeReason'],
                        style: TextStyle(fontSize: 12, color: Colors.brown.shade800, fontWeight: FontWeight.w600),
                      ),
                    ),
                  ],
                ),
              ),
            ],
            const SizedBox(height: 8),
            Text(
              task['description'],
              style: TextStyle(fontSize: 13, color: Colors.grey.shade800, height: 1.3),
            ),
          ],
        ),
      ),
    );
  }
}
