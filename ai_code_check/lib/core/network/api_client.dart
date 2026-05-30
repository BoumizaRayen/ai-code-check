import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'api_endpoints.dart';

/// Dio HTTP client with JWT interceptor
final dioProvider = Provider<Dio>((ref) {
  final dio = Dio(
    BaseOptions(
      baseUrl: ApiEndpoints.baseUrl,
      connectTimeout: const Duration(seconds: 15),
      receiveTimeout: const Duration(seconds: 30),
      sendTimeout: const Duration(seconds: 30),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ),
  );

  // Auth interceptor: automatically attach JWT token
  dio.interceptors.add(
    InterceptorsWrapper(
      onRequest: (options, handler) {
        final authBox = Hive.box('auth_box');
        final token = authBox.get('access_token');
        if (token != null && token.isNotEmpty) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        handler.next(options);
      },
      onError: (error, handler) {
        if (error.response?.statusCode == 401) {
          // Token expired — clear auth
          final authBox = Hive.box('auth_box');
          authBox.delete('access_token');
        }
        handler.next(error);
      },
    ),
  );

  // Logging interceptor (debug only)
  dio.interceptors.add(LogInterceptor(
    requestBody: true,
    responseBody: true,
    logPrint: (log) => print('[DIO] $log'),
  ));

  return dio;
});

/// API Exception helper
class ApiException implements Exception {
  final String message;
  final int? statusCode;

  ApiException(this.message, {this.statusCode});

  factory ApiException.fromDioError(DioException error) {
    switch (error.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
        return ApiException('Connexion au serveur expirée', statusCode: 408);
      case DioExceptionType.connectionError:
        return ApiException('Impossible de se connecter au serveur');
      case DioExceptionType.badResponse:
        final data = error.response?.data;
        String message = 'Erreur serveur';
        if (data is Map && data.containsKey('detail')) {
          message = data['detail'];
        }
        return ApiException(message, statusCode: error.response?.statusCode);
      default:
        return ApiException('Erreur inattendue');
    }
  }

  @override
  String toString() => message;
}
