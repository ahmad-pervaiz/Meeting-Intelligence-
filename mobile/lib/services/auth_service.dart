import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../models/auth_user.dart';
import 'api_service.dart';

/// Register / login HTTP calls + token persistence on device.
class AuthService {
  static const _tokenKey = 'auth_token';
  static const _userKey = 'auth_user';

  static Future<AuthSession> register({
    required String name,
    required String email,
    required String password,
  }) async {
    return _authCall('/api/auth/register', {
      'name': name.trim(),
      'email': email.trim(),
      'password': password,
    });
  }

  static Future<AuthSession> login({required String email, required String password}) async {
    return _authCall('/api/auth/login', {
      'email': email.trim(),
      'password': password,
    });
  }

  static Future<AuthSession> _authCall(String path, Map<String, String> body) async {
    final http.Response res;
    try {
      res = await http
          .post(
            Uri.parse('${ApiService.baseUrl}$path'),
            headers: const {'Content-Type': 'application/json'},
            body: jsonEncode(body),
          )
          .timeout(ApiService.authTimeout);
    } on TimeoutException {
      throw Exception('Could not reach the backend at ${ApiService.baseUrl}. Check the server URL from the settings icon.');
    } on SocketException {
      throw Exception('Could not reach the backend at ${ApiService.baseUrl}. Check the server URL from the settings icon.');
    }
    final decoded = jsonDecode(utf8.decode(res.bodyBytes)) as Map<String, dynamic>;
    if (res.statusCode >= 200 && res.statusCode < 300) {
      final session = AuthSession(
        token: decoded['access_token'] as String,
        user: AuthUser.fromJson(decoded['user'] as Map<String, dynamic>),
      );
      await _persist(session);
      ApiService.setAuthToken(session.token);
      return session;
    }
    throw Exception(decoded['detail']?.toString() ?? 'Request failed (${res.statusCode}).');
  }

  static Future<void> _persist(AuthSession session) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenKey, session.token);
    await prefs.setString(_userKey, jsonEncode(session.user.toJson()));
  }

  static Future<AuthSession?> loadPersistedSession() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString(_tokenKey);
    final rawUser = prefs.getString(_userKey);
    if (token == null || rawUser == null) return null;
    try {
      final user = AuthUser.fromJson(jsonDecode(rawUser) as Map<String, dynamic>);
      ApiService.setAuthToken(token);
      return AuthSession(token: token, user: user);
    } catch (_) {
      await signOut();
      return null;
    }
  }

  static Future<void> signOut() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenKey);
    await prefs.remove(_userKey);
    ApiService.setAuthToken(null);
  }
}
