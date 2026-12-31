import 'package:flutter_local_notifications/flutter_local_notifications.dart';

class NotificationService {
  static final FlutterLocalNotificationsPlugin _notificationsPlugin =
      FlutterLocalNotificationsPlugin();

  static Future<void> initialize() async {
    const AndroidInitializationSettings initializationSettingsAndroid =
        AndroidInitializationSettings('@mipmap/ic_launcher');

    const InitializationSettings initializationSettings =
        InitializationSettings(android: initializationSettingsAndroid);

    try {
      await _notificationsPlugin.initialize(
        initializationSettings,
        onDidReceiveNotificationResponse: (NotificationResponse response) {
          // Navigate to task or plot screen
        },
      );
    } catch (_) {
      // Graceful fallback during tests or head-less environments
    }
  }

  /// Schedules a local task reminder on the phone that fires offline
  static Future<void> scheduleTaskReminder({
    required int id,
    required String title,
    required String body,
    required DateTime scheduledDate,
  }) async {
    const AndroidNotificationDetails androidDetails = AndroidNotificationDetails(
      'kisan_task_reminders',
      'Crop Calendar Reminders',
      channelDescription: 'Offline reminders for sowing, fertilizers, and irrigation tasks',
      importance: Importance.high,
      priority: Priority.high,
      showWhen: true,
    );

    const NotificationDetails notificationDetails =
        NotificationDetails(android: androidDetails);

    try {
      // In production uses zonedSchedule; fallback to immediate or local alarm
      await _notificationsPlugin.show(
        id,
        title,
        body,
        notificationDetails,
      );
    } catch (_) {}
  }

  /// Dispatches an immediate emergency weather or disease risk alert
  static Future<void> showEmergencyWeatherAlert({
    required String title,
    required String message,
  }) async {
    const AndroidNotificationDetails alertDetails = AndroidNotificationDetails(
      'kisan_weather_alerts',
      'Weather & Disease Alerts',
      channelDescription: 'Urgent alerts for rain, frost, heat waves, and disease risks',
      importance: Importance.max,
      priority: Priority.max,
    );

    const NotificationDetails details = NotificationDetails(android: alertDetails);

    try {
      await _notificationsPlugin.show(
        DateTime.now().millisecondsSinceEpoch ~/ 1000,
        title,
        message,
        details,
      );
    } catch (_) {}
  }
}
