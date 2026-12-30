import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../services/api_service.dart';

class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key});

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> with SingleTickerProviderStateMixin {
  late final TabController _tabs;
  final _loginForm = GlobalKey<FormState>();
  final _registerForm = GlobalKey<FormState>();

  final _loginEmail = TextEditingController();
  final _loginPassword = TextEditingController();

  final _registerName = TextEditingController();
  final _registerEmail = TextEditingController();
  final _registerPassword = TextEditingController();
  final _registerConfirmPassword = TextEditingController();

  bool _loginObscure = true;
  bool _registerObscure = true;
  bool _registerConfirmObscure = true;
  bool? _serverReachable;

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 2, vsync: this);
    WidgetsBinding.instance.addPostFrameCallback((_) => _probeServer());
  }

  Future<void> _probeServer() async {
    final ok = await ApiService.checkHealth();
    if (mounted) setState(() => _serverReachable = ok);
  }

  Future<void> _openServerSettings() async {
    final controller = TextEditingController(text: ApiService.baseUrl);
    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: const Text('Backend Server URL'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              "Enter the backend base URL. For a real phone use your computer's LAN IP (e.g. http://192.168.1.50:8000). For the Android emulator keep http://10.0.2.2:8000.",
              style: TextStyle(fontSize: 13, color: Colors.black54),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: controller,
              autofocus: true,
              decoration: const InputDecoration(
                labelText: 'Base URL',
                prefixIcon: Icon(Icons.dns_rounded),
                border: OutlineInputBorder(),
              ),
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('Cancel')),
          FilledButton(
            onPressed: () async {
              await ApiService.updateBaseUrl(controller.text.trim());
              if (ctx.mounted) Navigator.of(ctx).pop();
              await _probeServer();
            },
            child: const Text('Save & Test'),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _tabs.dispose();
    _loginEmail.dispose();
    _loginPassword.dispose();
    _registerName.dispose();
    _registerEmail.dispose();
    _registerPassword.dispose();
    _registerConfirmPassword.dispose();
    super.dispose();
  }

  Future<void> _handleLogin() async {
    if (!_loginForm.currentState!.validate()) return;
    final provider = context.read<AuthProvider>();
    final ok = await provider.login(_loginEmail.text, _loginPassword.text);
    if (!ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(provider.errorMessage ?? 'Login failed.'), backgroundColor: Colors.red.shade600),
      );
    }
  }

  Future<void> _handleRegister() async {
    if (!_registerForm.currentState!.validate()) return;
    final provider = context.read<AuthProvider>();
    final ok = await provider.register(_registerName.text, _registerEmail.text, _registerPassword.text);
    if (!ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(provider.errorMessage ?? 'Registration failed.'), backgroundColor: Colors.red.shade600),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final busy = context.watch<AuthProvider>().isBusy;

    return Scaffold(
      backgroundColor: const Color(0xFFF2F4F8),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Align(
                alignment: Alignment.centerRight,
                child: _buildServerStatusPill(),
              ),
              const SizedBox(height: 12),
              Icon(Icons.mic_rounded, size: 56, color: theme.colorScheme.primary),
              const SizedBox(height: 12),
              Text(
                'Meeting Intelligence',
                textAlign: TextAlign.center,
                style: theme.textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 4),
              Text(
                'Bilingual (Urdu & English) meeting assistant',
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium?.copyWith(color: Colors.black54),
              ),
              const SizedBox(height: 28),
              Card(
                elevation: 2,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                child: Column(
                  children: [
                    TabBar(
                      controller: _tabs,
                      labelColor: theme.colorScheme.primary,
                      indicatorColor: theme.colorScheme.primary,
                      tabs: const [
                        Tab(text: 'Sign in'),
                        Tab(text: 'Create account'),
                      ],
                    ),
                    SizedBox(
                      height: 470,
                      child: TabBarView(
                        controller: _tabs,
                        children: [
                          _buildLoginForm(theme, busy),
                          _buildRegisterForm(theme, busy),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildServerStatusPill() {
    final reachable = _serverReachable;
    final color = reachable == null
        ? Colors.grey
        : reachable
            ? Colors.green
            : Colors.orange;
    final label = reachable == null
        ? 'Checking…'
        : reachable
            ? 'Server online'
            : 'Server unreachable';
    return InkWell(
      onTap: _openServerSettings,
      borderRadius: BorderRadius.circular(20),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.12),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: color, width: 1),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.circle, size: 8, color: color),
            const SizedBox(width: 6),
            Text(label, style: TextStyle(color: color, fontSize: 11.5, fontWeight: FontWeight.w600)),
            const SizedBox(width: 6),
            Icon(Icons.settings, size: 13, color: color),
          ],
        ),
      ),
    );
  }

  Widget _buildLoginForm(ThemeData theme, bool busy) {
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Form(
        key: _loginForm,
        child: Column(
          children: [
            TextFormField(
              controller: _loginEmail,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(labelText: 'Email', prefixIcon: Icon(Icons.mail_outline)),
              validator: (v) => v == null || !v.contains('@') ? 'Enter a valid email' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _loginPassword,
              obscureText: _loginObscure,
              decoration: InputDecoration(
                labelText: 'Password',
                prefixIcon: const Icon(Icons.lock_outline),
                suffixIcon: IconButton(
                  icon: Icon(_loginObscure ? Icons.visibility_off : Icons.visibility),
                  onPressed: () => setState(() => _loginObscure = !_loginObscure),
                ),
              ),
              validator: (v) => v == null || v.isEmpty ? 'Enter your password' : null,
            ),
            const SizedBox(height: 20),
            FilledButton(
              onPressed: busy ? null : _handleLogin,
              style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(46)),
              child: busy
                  ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Text('Sign in'),
            ),
            const SizedBox(height: 10),
            Text(
              'Your session stays on this device until you sign out.',
              textAlign: TextAlign.center,
              style: theme.textTheme.bodySmall?.copyWith(color: Colors.black54),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRegisterForm(ThemeData theme, bool busy) {
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Form(
        key: _registerForm,
        child: Column(
          children: [
            TextFormField(
              controller: _registerName,
              decoration: const InputDecoration(labelText: 'Full name', prefixIcon: Icon(Icons.badge_outlined)),
              validator: (v) => v == null || v.trim().isEmpty ? 'Enter your name' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _registerEmail,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(labelText: 'Email', prefixIcon: Icon(Icons.mail_outline)),
              validator: (v) => v == null || !v.contains('@') ? 'Enter a valid email' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _registerPassword,
              obscureText: _registerObscure,
              decoration: InputDecoration(
                labelText: 'Password (min 8 characters)',
                prefixIcon: const Icon(Icons.lock_outline),
                suffixIcon: IconButton(
                  icon: Icon(_registerObscure ? Icons.visibility_off : Icons.visibility),
                  onPressed: () => setState(() => _registerObscure = !_registerObscure),
                ),
              ),
              validator: (v) => v == null || v.length < 8 ? 'Password must be at least 8 characters' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _registerConfirmPassword,
              obscureText: _registerConfirmObscure,
              decoration: InputDecoration(
                labelText: 'Confirm password',
                prefixIcon: const Icon(Icons.lock_person_outlined),
                suffixIcon: IconButton(
                  icon: Icon(_registerConfirmObscure ? Icons.visibility_off : Icons.visibility),
                  onPressed: () => setState(() => _registerConfirmObscure = !_registerConfirmObscure),
                ),
              ),
              validator: (v) {
                if (v == null || v.isEmpty) return 'Re-enter your password';
                if (v != _registerPassword.text) return 'Passwords do not match';
                return null;
              },
            ),
            const SizedBox(height: 20),
            FilledButton(
              onPressed: busy ? null : _handleRegister,
              style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(46)),
              child: busy
                  ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Text('Create account'),
            ),
            const SizedBox(height: 10),
            Text(
              'Passwords are hashed with bcrypt before storage.',
              textAlign: TextAlign.center,
              style: theme.textTheme.bodySmall?.copyWith(color: Colors.black54),
            ),
          ],
        ),
      ),
    );
  }
}
