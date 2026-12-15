#!/usr/bin/env bash
# Checks the Android release build made by `./gradlew bundleRelease assembleRelease`
# after tools/android_release.py. Usage:
#   tools/android_check.sh [unsigned|signed]
# Needs ANDROID_HOME (aapt2 from build-tools) and a JDK (jarsigner).
set -euo pipefail
MODE="${1:-unsigned}"
cd "$(dirname "$0")/.."
AAB=android/app/build/outputs/bundle/release/app-release.aab
if [ "$MODE" = signed ]; then APK=android/app/build/outputs/apk/release/app-release.apk
else APK=android/app/build/outputs/apk/release/app-release-unsigned.apk; fi
AAPT2=$(ls -d "$ANDROID_HOME"/build-tools/*/aapt2 | sort -V | tail -1)
fail() { echo "FAIL: $*"; exit 1; }
[ -f "$AAB" ] || fail "no $AAB"
[ -f "$APK" ] || fail "no $APK"

# 1. Web app inside: same Vite build as the website, without team/provider pages
LIST=$(unzip -l "$AAB")
for f in index.html sw.js config.js manifest.webmanifest js/cloud.js; do
  grep -q "base/assets/public/$f\$" <<<"$LIST" || fail "AAB lacks public/$f"
done
grep -qE "public/(admin|provider)\.html" <<<"$LIST" && fail "AAB contains a team/provider page"
grep -qE "\.(jks|keystore|p12)\$" <<<"$LIST" && fail "AAB contains a keystore"

# 2. Manifest of the release variant
BADGING=$("$AAPT2" dump badging "$APK")
XML=$("$AAPT2" dump xmltree --file AndroidManifest.xml "$APK")
grep -q "package: name='app.yalla.egypt'" <<<"$BADGING" || fail "package name"
VC=$(sed -n "s/.*versionCode='\([0-9]*\)'.*/\1/p" <<<"$BADGING" | head -1)
[ -n "$VC" ] && [ "$VC" -gt 1 ] || fail "versionCode not set ($VC)"
TS=$(sed -n "s/^targetSdkVersion:'\([0-9]*\)'.*/\1/p" <<<"$BADGING")
[ "${TS:-0}" -ge 35 ] || fail "targetSdkVersion $TS < 35 (Google Play minimum)"
grep -q "application-debuggable" <<<"$BADGING" && fail "release is debuggable"
grep -q 'android:allowBackup.*=false' <<<"$XML" || grep -q 'allowBackup(0x01010280)=false' <<<"$XML" || fail "allowBackup is not false"
grep -q 'usesCleartextTraffic.*=false' <<<"$XML" || fail "cleartext traffic not off"
PERMS=$(sed -n "s/^uses-permission: name='\([^']*\)'.*/\1/p" <<<"$BADGING" | sort | tr '\n' ' ')
for p in $PERMS; do
  case "$p" in
    android.permission.INTERNET|android.permission.ACCESS_COARSE_LOCATION|android.permission.ACCESS_FINE_LOCATION) ;;
    android.permission.ACCESS_NETWORK_STATE) ;;          # added by Capacitor
    app.yalla.egypt.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION) ;;  # androidx internal
    *) fail "unexpected permission $p" ;;
  esac
done

# 3. Signing
if [ "$MODE" = signed ]; then
  jarsigner -verify "$AAB" >/dev/null || fail "AAB signature does not verify"
  "$(ls -d "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -1)" verify "$APK" >/dev/null 2>&1 || fail "APK signature does not verify"
else
  unzip -l "$AAB" | grep -q "META-INF/.*\.\(RSA\|EC\|DSA\)\$" && fail "unsigned build carries a signature"
fi
echo "Android release OK ($MODE): versionCode $VC, targetSdk $TS, not debuggable, no backup, no cleartext, permissions: $PERMS, web app inside without team/provider pages"
