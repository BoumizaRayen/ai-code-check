/// API Configuration
class ApiEndpoints {
  ApiEndpoints._();

  // Change this to your backend URL
  static const String baseUrl = 'http://localhost:8000'; // Web/iOS/Windows
  // static const String baseUrl = 'http://10.0.2.2:8000'; // Android emulator

  // Auth
  static const String register = '/api/v1/auth/register';
  static const String login = '/api/v1/auth/login';
  static const String me = '/api/v1/auth/me';
  static const String profile = '/api/v1/auth/profile';

  // Analysis
  static const String analyzeFile = '/api/v1/analyze/file';
  static const String history = '/api/v1/analyze/history';
  static String analysisDetail(int id) => '/api/v1/analyze/$id';

  // Stats
  static const String stats = '/api/v1/stats/summary';
}
