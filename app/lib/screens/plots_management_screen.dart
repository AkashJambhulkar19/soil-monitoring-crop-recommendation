import 'package:flutter/material.dart';
import '../models/plot.dart';
import '../services/unit_service.dart';
import '../theme/app_theme.dart';
import 'soil_input_screen.dart';

class PlotsManagementScreen extends StatefulWidget {
  const PlotsManagementScreen({super.key});

  @override
  State<PlotsManagementScreen> createState() => _PlotsManagementScreenState();
}

class _PlotsManagementScreenState extends State<PlotsManagementScreen> {
  final List<Plot> _plots = [
    Plot(
      id: 'plot_01',
      name: 'Main Farm (Plot 1)',
      areaHa: 0.8094,
      originalUnit: 'acre',
      originalArea: 2.0,
      soilType: 'black',
      irrigationSource: 'borewell',
      previousCrop: 'Soybean',
      nodeId: 'NODE_ESP32_01',
    ),
    Plot(
      id: 'plot_02',
      name: 'South Field (Plot 2)',
      areaHa: 0.5058,
      originalUnit: 'bigha',
      originalArea: 2.0,
      soilType: 'red',
      irrigationSource: 'drip',
      previousCrop: 'Cotton',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('My Farm Plots'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(14),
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

          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Registered Plots (${_plots.length})',
                style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold, color: AppTheme.textDark),
              ),
              ElevatedButton.icon(
                style: ElevatedButton.styleFrom(
                  minimumSize: const Size(130, 44),
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                ),
                onPressed: _showAddPlotDialog,
                icon: const Icon(Icons.add_location_alt, size: 20),
                label: const Text('ADD PLOT', style: TextStyle(fontSize: 14)),
              ),
            ],
          ),
          const SizedBox(height: 12),

          ..._plots.map((plot) => _plotCard(plot)).toList(),
        ],
      ),
    );
  }

  Widget _plotCard(Plot plot) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    plot.name,
                    style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold),
                  ),
                ),
                if (plot.nodeId != null)
                  Chip(
                    avatar: const Icon(Icons.sensors, size: 16, color: Colors.green),
                    label: Text(plot.nodeId!),
                    backgroundColor: Colors.green.shade50,
                  )
                else
                  OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size(90, 32),
                      padding: const EdgeInsets.symmetric(horizontal: 8),
                    ),
                    onPressed: () => _pairNode(plot),
                    icon: const Icon(Icons.qr_code, size: 16),
                    label: const Text('Pair Node', style: TextStyle(fontSize: 12)),
                  ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              'Area: ${plot.originalArea} ${plot.originalUnit.toUpperCase()} (${plot.areaHa.toStringAsFixed(3)} ha)',
              style: TextStyle(color: Colors.green.shade900, fontWeight: FontWeight.bold, fontSize: 13.5),
            ),
            const SizedBox(height: 4),
            Text(
              'Soil: ${plot.soilType.toUpperCase()} | Irrigation: ${plot.irrigationSource.toUpperCase()}',
              style: TextStyle(color: Colors.grey.shade700, fontSize: 12.5),
            ),
            const Divider(height: 18),
            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(
                    minimumSize: const Size(140, 38),
                  ),
                  onPressed: () {
                    Navigator.of(context).push(
                      MaterialPageRoute(
                        builder: (_) => SoilInputScreen(
                          plotId: plot.id,
                          plotName: plot.name,
                        ),
                      ),
                    );
                  },
                  icon: const Icon(Icons.edit_note, size: 18),
                  label: const Text('Soil Health Card', style: TextStyle(fontSize: 13)),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  void _showAddPlotDialog() {
    final nameCtrl = TextEditingController(text: 'East Farm');
    final areaCtrl = TextEditingController(text: '1.5');
    String unit = 'acre';
    String soil = 'black';
    String irrig = 'borewell';

    showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (context, setModalState) {
          final double areaVal = double.tryParse(areaCtrl.text) ?? 1.0;
          final double ha = UnitService.toHectares(areaVal, unit);

          return AlertDialog(
            title: const Text('Add New Land Plot'),
            content: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'Plot Name')),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: areaCtrl,
                          keyboardType: TextInputType.number,
                          decoration: const InputDecoration(labelText: 'Area'),
                          onChanged: (_) => setModalState(() {}),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: DropdownButtonFormField<String>(
                          value: unit,
                          decoration: const InputDecoration(labelText: 'Unit'),
                          items: const [
                            DropdownMenuItem(value: 'acre', child: Text('Acre')),
                            DropdownMenuItem(value: 'hectare', child: Text('Hectare')),
                            DropdownMenuItem(value: 'guntha', child: Text('Guntha')),
                            DropdownMenuItem(value: 'bigha', child: Text('Bigha')),
                          ],
                          onChanged: (val) => setModalState(() => unit = val ?? 'acre'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 6),
                  Text('Converted: ${ha.toStringAsFixed(3)} Hectares', style: TextStyle(color: Colors.green.shade900, fontWeight: FontWeight.bold, fontSize: 12)),
                  const SizedBox(height: 10),
                  DropdownButtonFormField<String>(
                    value: soil,
                    decoration: const InputDecoration(labelText: 'Soil Type'),
                    items: const [
                      DropdownMenuItem(value: 'black', child: Text('Black Soil')),
                      DropdownMenuItem(value: 'red', child: Text('Red Soil')),
                      DropdownMenuItem(value: 'alluvial', child: Text('Alluvial Soil')),
                    ],
                    onChanged: (val) => setModalState(() => soil = val ?? 'black'),
                  ),
                ],
              ),
            ),
            actions: [
              TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
              ElevatedButton(
                onPressed: () {
                  setState(() {
                    _plots.add(
                      Plot(
                        id: 'plot_${DateTime.now().millisecondsSinceEpoch}',
                        name: nameCtrl.text,
                        areaHa: ha,
                        originalUnit: unit,
                        originalArea: areaVal,
                        soilType: soil,
                        irrigationSource: irrig,
                      ),
                    );
                  });
                  Navigator.pop(ctx);
                },
                child: const Text('Save Plot'),
              ),
            ],
          );
        },
      ),
    );
  }

  void _pairNode(Plot plot) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Pairing QR code scanner launched for ${plot.name}'),
        backgroundColor: AppTheme.primaryGreen,
      ),
    );
  }
}
