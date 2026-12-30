import 'package:flutter/foundation.dart';

import '../models/auth_user.dart';
import '../services/auth_service.dart';

enum AuthStatus { loading, signedOut, signedIn }

class AuthProvider extends ChangeNotifier {
  AuthStatus _status = AuthStatus.loading;
  AuthUser? _user;
  String? _errorMessage;
  bool _isBusy = false;

  AuthStatus get status => _status;
  AuthUser? get user => _user;
  String? get errorMessage => _errorMessage;
  bool get isBusy => _isBusy;

  Future<void> bootstrap() async {
    final session = await AuthService.loadPersistedSession();
    _user = session?.user;
    _status = session == null ? AuthStatus.signedOut : AuthStatus.signedIn;
    notifyListeners();
  }

  Future<bool> login(String email, String password) async {
    return _run(() => AuthService.login(email: email, password: password));
  }

  Future<bool> register(String name, String email, String password) async {
    return _run(() => AuthService.register(name: name, email: email, password: password));
  }

  Future<void> signOut() async {
    await AuthService.signOut();
    _user = null;
    _status = AuthStatus.signedOut;
    notifyListeners();
  }

  Future<bool> _run(Future<AuthSession> Function() work) async {
    _isBusy = true;
    _errorMessage = null;
    notifyListeners();
    try {
      final session = await work();
      _user = session.user;
      _status = AuthStatus.signedIn;
      return true;
    } catch (e) {
      _errorMessage = e.toString().replaceFirst('Exception: ', '');
      return false;
    } finally {
      _isBusy = false;
      notifyListeners();
    }
  }
}
