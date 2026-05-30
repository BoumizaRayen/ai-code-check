import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_endpoints.dart';
import '../data/models/user_model.dart';

/// Auth state
enum AuthStatus { initial, authenticated, unauthenticated, loading }

class AuthState {
  final AuthStatus status;
  final UserModel? user;
  final String? error;

  const AuthState({
    this.status = AuthStatus.initial,
    this.user,
    this.error,
  });

  AuthState copyWith({AuthStatus? status, UserModel? user, String? error}) {
    return AuthState(
      status: status ?? this.status,
      user: user ?? this.user,
      error: error,
    );
  }
}

/// Auth notifier using Riverpod 3.x Notifier
final authProvider =
    NotifierProvider<AuthNotifier, AuthState>(AuthNotifier.new);

class AuthNotifier extends Notifier<AuthState> {
  @override
  AuthState build() {
    _checkAuth();
    return const AuthState();
  }

  Dio get _dio => ref.read(dioProvider);

  Future<void> _checkAuth() async {
    final authBox = Hive.box('auth_box');
    final token = authBox.get('access_token');

    if (token != null && token.isNotEmpty) {
      try {
        final response = await _dio.get(ApiEndpoints.me);
        final data = response.data['data'];
        final user = UserModel.fromJson(data);
        state = AuthState(status: AuthStatus.authenticated, user: user);
      } catch (e) {
        authBox.delete('access_token');
        state = const AuthState(status: AuthStatus.unauthenticated);
      }
    } else {
      state = const AuthState(status: AuthStatus.unauthenticated);
    }
  }

  Future<void> register(String name, String email, String password) async {
    state = state.copyWith(status: AuthStatus.loading, error: null);

    try {
      final response = await _dio.post(ApiEndpoints.register, data: {
        'name': name,
        'email': email,
        'password': password,
      });

      final data = response.data['data'];
      final token = data['access_token'];
      final user = UserModel.fromJson(data['user']);

      final authBox = Hive.box('auth_box');
      await authBox.put('access_token', token);

      state = AuthState(status: AuthStatus.authenticated, user: user);
    } on DioException catch (e) {
      final error = ApiException.fromDioError(e);
      state = state.copyWith(
        status: AuthStatus.unauthenticated,
        error: error.message,
      );
      rethrow;
    }
  }

  Future<void> login(String email, String password) async {
    state = state.copyWith(status: AuthStatus.loading, error: null);

    try {
      final response = await _dio.post(ApiEndpoints.login, data: {
        'email': email,
        'password': password,
      });

      final data = response.data['data'];
      final token = data['access_token'];
      final user = UserModel.fromJson(data['user']);

      final authBox = Hive.box('auth_box');
      await authBox.put('access_token', token);

      state = AuthState(status: AuthStatus.authenticated, user: user);
    } on DioException catch (e) {
      final error = ApiException.fromDioError(e);
      state = state.copyWith(
        status: AuthStatus.unauthenticated,
        error: error.message,
      );
      rethrow;
    }
  }

  Future<void> updateProfile({String? name, String? email}) async {
    try {
      final data = <String, dynamic>{};
      if (name != null) data['name'] = name;
      if (email != null) data['email'] = email;

      final response = await _dio.put(ApiEndpoints.profile, data: data);
      final userData = response.data['data'];
      final user = UserModel.fromJson(userData);
      state = state.copyWith(user: user);
    } on DioException catch (e) {
      throw ApiException.fromDioError(e);
    }
  }

  Future<void> logout() async {
    final authBox = Hive.box('auth_box');
    await authBox.delete('access_token');
    state = const AuthState(status: AuthStatus.unauthenticated);
  }
}
