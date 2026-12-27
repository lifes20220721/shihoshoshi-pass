# Android 1.2.1: system bars and reviewer entry

Applies to `com.shihoshoshipass.app`, versionCode 7. Internal testing only;
Alpha distribution requires a separate instruction after device verification.

## Cause and implementation

Capacitor 8.6.0's SystemBars listener passes system-bar insets through to Chromium
when WebView >= 140 reports `viewport-fit=cover`. The outer mobile shell has that
viewport, but the bundled study pages do not provide equivalent safe-area CSS.
Padding an individual header would also leave scrollable and fixed iframe
content exposed to the bars.

`mobile/android-templates/PassWindowInsets.java` owns the Android decor padding:

- The whole WebView, including study iframe and settings/login, stays within
  status bars, navigation bars and display cutouts in portrait and landscape.
- Bottom padding is the maximum of navigation-bar and IME insets. Redispatch,
  keyboard dismissal and rotation derive from the original padding.
- Handled insets are zeroed for descendants (including ignoring-visibility bar
  values), without returning `CONSUMED`, to prevent duplicate Chromium/CSS
  padding while retaining subsequent inset dispatch.
- The generator disables Capacitor's competing SystemBars inset handler for
  **司法書士PASS on Android only**, then installs the listener after
  `BridgeActivity.onCreate`. System-bar styling remains managed by Capacitor.

No mobile HTML/CSS/content source or public Web file changes are needed.
`mobile/src/main.mjs` and `mobile/src/app.css` remain unchanged. In particular,
the reviewer card retains its existing position, label and navigation:

ホーム → 学習通知・バックアップ → 審査用アクセス / Reviewer access → Username / Password

## Automated checks

- `cd mobile && npm test`
- `python3 -m unittest discover -s mobile/tests/jvm -p 'test_*.py'`
  executes the production native store/inset implementations with JVM adapters.
  Insets cover portrait gesture navigation, three-button navigation, landscape
  cutouts, keyboard show/dismissal, hidden bars, redispatch and activity recreation.
- `cd mobile && node tests/reviewer-ui.cjs` exercises the built application and
  authentication handler, including exact entry labels/order, login failure and
  success, full study, logout, revoked access and retained learning history.
- `cd mobile && npm run test:browser` and repository Web unit/browser suites.
- The AAB CI compiles against Android 36, verifies the generated configuration,
  listener source and lifecycle installation, and builds an unsigned release.
- Before internal delivery, verify provenance, SHA-256, package/version,
  original upload certificate, bundled native listener, disabled feature flags
  and unchanged Web assets. Play delivery compares all non-internal tracks
  before/after and reads back the internal bundle hash/status.

## Device acceptance after internal update

Update through Google Play without uninstalling, confirm version 1.2.1, then:

1. On Galaxy S24, scroll both the outer home/settings and full study pages to
   both ends. Status/navigation bars must never cover text, controls or answers.
2. Repeat in portrait/landscape and with gesture/three-button navigation.
3. Open reviewer access using the same path, focus Username/Password, show and
   dismiss the keyboard; verify fields/buttons stay reachable and no blank gap
   remains. Log in with the already-issued account and open full study.
4. Restart the app, verify saved study progress, and open the related app in
   Google Play. Do not make a purchase solely for this check.

JVM and desktop browser checks do not replace rendering verification on the
reported Galaxy device. No public Web deployment is part of this change.
