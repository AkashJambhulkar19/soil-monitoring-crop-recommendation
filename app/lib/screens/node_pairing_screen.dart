import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class NodePairingScreen extends StatefulWidget {
  final String plotId;
  final String plotName;

  const NodePairingScreen({
    super.key,
    required this.plotId,
    required this.plotName,
  });

  @override
  State<NodePairingScreen> createState() => _NodePairingScreenState();
}

class _NodePairingScreenState extends State<NodePairingScreen> {
  int _currentStep = 0;
  String _scannedNodeId = 'NODE_ESP32_P01';
  String _pairingToken = 'tok_esp32_field_99a';

  final _wifiSsidController = TextEditingController(text: 'Kisan_Farm_WiFi');
  final _wifiPassController = TextEditingController(text: 'kisan@1234');
  bool _isProvisioning = false;
  bool _isPairedSuccess = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Pair Node to ${widget.plotName}'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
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
            const SizedBox(height: 16),

            // Step Progress Stepper
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _stepTitle(),
                      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold, color: AppTheme.textDark),
                    ),
                    const SizedBox(height: 14),

                    if (_currentStep == 0) ...[
                      // Step 0: QR Scan simulation
                      Container(
                        height: 200,
                        width: double.infinity,
                        decoration: BoxDecoration(
                          color: Colors.grey.shade100,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: AppTheme.primaryGreen, width: 2),
                        ),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(Icons.qr_code_scanner, size: 70, color: AppTheme.primaryGreen),
                            const SizedBox(height: 10),
                            const Text(
                              'Scan the QR Sticker on your ESP32 Node',
                              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                            ),
                            const SizedBox(height: 4),
                            Text(
                              'QR Payload: {"nodeId": "$_scannedNodeId"}',
                              style: TextStyle(fontSize: 12, color: Colors.grey.shade700),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 16),
                      ElevatedButton.icon(
                        onPressed: () {
                          setState(() {
                            _currentStep = 1;
                          });
                        },
                        icon: const Icon(Icons.qr_code),
                        label: const Text('SCAN NODE QR CODE'),
                      ),
                    ] else if (_currentStep == 1) ...[
                      // Step 1: Send Wi-Fi credentials over BLE/SoftAP
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.green.shade50,
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Row(
                          children: [
                            const Icon(Icons.bluetooth_searching, color: AppTheme.primaryGreen),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                'Connected to Node [$_scannedNodeId] over Bluetooth LE',
                                style: TextStyle(fontWeight: FontWeight.bold, color: Colors.green.shade900),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      TextFormField(
                        controller: _wifiSsidController,
                        decoration: const InputDecoration(labelText: 'Farm Wi-Fi SSID / Hotspot Name'),
                      ),
                      const SizedBox(height: 10),
                      TextFormField(
                        controller: _wifiPassController,
                        obscureText: true,
                        decoration: const InputDecoration(labelText: 'Wi-Fi Password'),
                      ),
                      const SizedBox(height: 16),
                      if (_isProvisioning) ...[
                        const LinearProgressIndicator(),
                        const SizedBox(height: 8),
                        const Center(child: Text('Sending Wi-Fi credentials to ESP32 node...')),
                      ] else ...[
                        ElevatedButton.icon(
                          onPressed: _startProvisioning,
                          icon: const Icon(Icons.wifi_tethering),
                          label: const Text('PROVISION & BIND NODE'),
                        ),
                      ],
                    ] else ...[
                      // Step 2: Success
                      Container(
                        padding: const EdgeInsets.all(20),
                        decoration: BoxDecoration(
                          color: Colors.green.shade50,
                          borderRadius: BorderRadius.circular(16),
                        ),
                        child: Column(
                          children: [
                            const Icon(Icons.check_circle, color: AppTheme.primaryGreen, size: 64),
                            const SizedBox(height: 12),
                            Text(
                              'Node Successfully Paired!',
                              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18, color: Colors.green.shade900),
                            ),
                            const SizedBox(height: 6),
                            Text(
                              'Node [$_scannedNodeId] is now broadcasting live telemetry to "${widget.plotName}".',
                              textAlign: TextAlign.center,
                              style: TextStyle(fontSize: 13.5, color: Colors.grey.shade800),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 16),
                      ElevatedButton(
                        onPressed: () => Navigator.pop(context),
                        child: const Text('BACK TO DASHBOARD'),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  String _stepTitle() {
    switch (_currentStep) {
      case 0:
        return 'Step 1: Scan Device QR Code';
      case 1:
        return 'Step 2: Configure Wi-Fi via BLE';
      case 2:
        return 'Step 3: Device Online & Linked';
      default:
        return '';
    }
  }

  void _startProvisioning() async {
    setState(() => _isProvisioning = true);
    await Future.delayed(const Duration(seconds: 2));
    setState(() {
      _isProvisioning = false;
      _isPairedSuccess = true;
      _currentStep = 2;
    });
  }
}
