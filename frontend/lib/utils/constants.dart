class AppConstants {
  static const String appName = 'LectureScribe';
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://127.0.0.1:8000',
  );
  static const int connectTimeout = 30000;
  static const int receiveTimeout = 300000;
  static const int maxFileSize = 500 * 1024 * 1024;

  static const List<String> allowedAudioExtensions = [
    '.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.aiff'
  ];

  static const Map<String, String> languages = {
    'auto': 'Auto Detect',
    'en': 'English',
    'ta': 'Tamil',
  };
}