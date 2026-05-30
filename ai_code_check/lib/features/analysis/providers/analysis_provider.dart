import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_endpoints.dart';
import '../data/models/analysis_models.dart';

/// Analysis state
class AnalysisState {
  final bool isLoading;
  final AnalysisResult? result;
  final String? error;
  final double progress;

  const AnalysisState({
    this.isLoading = false,
    this.result,
    this.error,
    this.progress = 0,
  });

  AnalysisState copyWith({
    bool? isLoading,
    AnalysisResult? result,
    String? error,
    double? progress,
  }) {
    return AnalysisState(
      isLoading: isLoading ?? this.isLoading,
      result: result ?? this.result,
      error: error,
      progress: progress ?? this.progress,
    );
  }
}

/// Analysis notifier using Riverpod 3.x Notifier
final analysisProvider =
    NotifierProvider<AnalysisNotifier, AnalysisState>(AnalysisNotifier.new);

class AnalysisNotifier extends Notifier<AnalysisState> {
  @override
  AnalysisState build() => const AnalysisState();

  Dio get _dio => ref.read(dioProvider);

  // analyzeFile from path removed to avoid dart:io issues on Web.

  Future<void> analyzeFile(List<int> bytes, String fileName) async {
    state = const AnalysisState(isLoading: true, progress: 0);

    try {
      final formData = FormData.fromMap({
        'file': MultipartFile.fromBytes(bytes, filename: fileName),
      });

      state = state.copyWith(progress: 0.3);

      final response = await _dio.post(
        ApiEndpoints.analyzeFile,
        data: formData,
        options: Options(
          contentType: 'multipart/form-data',
          sendTimeout: const Duration(seconds: 60),
          receiveTimeout: const Duration(seconds: 60),
        ),
        onSendProgress: (sent, total) {
          if (total > 0) {
            state = state.copyWith(progress: 0.1 + (sent / total) * 0.3);
          }
        },
      );

      state = state.copyWith(progress: 0.8);

      final data = response.data['data'];
      final result = AnalysisResult.fromJson(data);

      state = AnalysisState(
        isLoading: false,
        result: result,
        progress: 1.0,
      );
    } on DioException catch (e) {
      final error = ApiException.fromDioError(e);
      state = AnalysisState(error: error.message);
    } catch (e) {
      state = AnalysisState(error: e.toString());
    }
  }

  void reset() {
    state = const AnalysisState();
  }
}

/// History provider
final historyProvider = FutureProvider<List<AnalysisListItem>>((ref) async {
  final dio = ref.watch(dioProvider);
  try {
    final response = await dio.get(ApiEndpoints.history);
    final data = response.data['data'] as List;
    return data.map((e) => AnalysisListItem.fromJson(e)).toList();
  } on DioException catch (e) {
    throw ApiException.fromDioError(e);
  }
});

/// Single analysis detail
final analysisDetailProvider =
    FutureProvider.family<AnalysisResult, int>((ref, id) async {
  final dio = ref.watch(dioProvider);
  try {
    final response = await dio.get(ApiEndpoints.analysisDetail(id));
    final data = response.data['data'];
    return AnalysisResult.fromJson(data);
  } on DioException catch (e) {
    throw ApiException.fromDioError(e);
  }
});

/// Stats provider
final statsProvider = FutureProvider<StatsModel>((ref) async {
  final dio = ref.watch(dioProvider);
  try {
    final response = await dio.get(ApiEndpoints.stats);
    return StatsModel.fromJson(response.data['data']);
  } on DioException catch (e) {
    throw ApiException.fromDioError(e);
  }
});
