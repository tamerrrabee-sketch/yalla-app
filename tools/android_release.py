#!/usr/bin/env python3
"""Configures the generated Capacitor Android project (android/) for Yalla.

android/ is generated in CI with `npx cap add android` (not committed); this
script is the single place that turns it into the Yalla app, for the debug APK
(android.yml) and the Play-ready release build (android-release.yml).

What it sets (idempotent):
  * AndroidManifest.xml: permissions the app uses today — INTERNET and location
    (SOS message, near me); allowBackup="false" (journal, medical card and trip
    plan stay on the phone, not copied to a cloud backup); no cleartext HTTP.
  * app/build.gradle:
      - versionCode / versionName from YALLA_VERSION_CODE (default: number of
        commits on HEAD, which only grows on main) and package.json "version";
      - a "release" signing config read ONLY from environment variables
        (YALLA_UPLOAD_KEYSTORE = path to the upload keystore file,
        YALLA_UPLOAD_KEYSTORE_PASSWORD, YALLA_UPLOAD_KEY_ALIAS,
        YALLA_UPLOAD_KEY_PASSWORD). Without them the release build is
        unsigned. No key, password or keystore is ever written to the repo.
      - release: not debuggable, no minify (the app is a web bundle).

  python3 tools/android_release.py          # write
  python3 tools/android_release.py --check  # exit 1 if android/ differs
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANDROID = ROOT / "android"
MANIFEST = ANDROID / "app" / "src" / "main" / "AndroidManifest.xml"
GRADLE = ANDROID / "app" / "build.gradle"

PERMISSIONS = [
    "android.permission.INTERNET",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_FINE_LOCATION",
]

SIGNING_BLOCK = """    // Yalla release signing: read only from environment variables (never committed).
    // Without YALLA_UPLOAD_KEYSTORE the release build is unsigned.
    signingConfigs {
        release {
            def ks = System.getenv('YALLA_UPLOAD_KEYSTORE')
            if (ks && file(ks).exists()) {
                storeFile file(ks)
                storePassword System.getenv('YALLA_UPLOAD_KEYSTORE_PASSWORD')
                keyAlias System.getenv('YALLA_UPLOAD_KEY_ALIAS')
                keyPassword System.getenv('YALLA_UPLOAD_KEY_PASSWORD')
            }
        }
    }
"""

RELEASE_BLOCK = """        release {
            minifyEnabled false
            debuggable false
            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'
            def ks = System.getenv('YALLA_UPLOAD_KEYSTORE')
            if (ks && file(ks).exists()) {
                signingConfig signingConfigs.release
            }
        }"""


def version():
    code = os.environ.get("YALLA_VERSION_CODE")
    if not code:
        code = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    if not code.isdigit() or not (0 < int(code) < 2100000000):
        sys.exit(f"bad version code: {code!r}")
    base = json.loads((ROOT / "package.json").read_text())["version"]
    return int(code), f"{base}.{code}"


def manifest(text):
    for p in PERMISSIONS:
        tag = f'<uses-permission android:name="{p}" />'
        if tag not in text:
            text = text.replace("</manifest>", f"    {tag}\n</manifest>")
    text = re.sub(r'android:allowBackup="\w+"', 'android:allowBackup="false"', text)
    if "android:usesCleartextTraffic" not in text:
        text = text.replace('android:allowBackup="false"',
                            'android:allowBackup="false"\n        android:usesCleartextTraffic="false"', 1)
    return text


def gradle(text, code, name):
    text = re.sub(r"versionCode \d+", f"versionCode {code}", text)
    text = re.sub(r'versionName "[^"]*"', f'versionName "{name}"', text)
    if "signingConfigs {" not in text:
        text = text.replace("    buildTypes {", SIGNING_BLOCK + "    buildTypes {", 1)
    text, n = re.subn(r"(    buildTypes \{\n)        release \{\n(?:            .*\n|                .*\n)*?        \}",
                      lambda m: m.group(1) + RELEASE_BLOCK, text, count=1)
    if n != 1:
        sys.exit("app/build.gradle: buildTypes.release not found")
    return text


def main():
    check = "--check" in sys.argv
    if not GRADLE.exists() or not MANIFEST.exists():
        sys.exit("android/ not found: run `npx cap add android` first")
    code, name = version()
    changed = []
    for path, fn in ((MANIFEST, manifest), (GRADLE, lambda t: gradle(t, code, name))):
        old = path.read_text()
        new = fn(old)
        if new != old:
            changed.append(path.relative_to(ROOT))
            if not check:
                path.write_text(new)
    # sanity: never a secret value in the files
    for path in (MANIFEST, GRADLE):
        t = path.read_text()
        if re.search(r"(storePassword|keyPassword)\s+['\"]", t):
            sys.exit(f"{path}: a literal password is not allowed")
    if check:
        if changed:
            print("android/ differs from tools/android_release.py: " + ", ".join(map(str, changed)))
            sys.exit(1)
        print(f"android/ config OK (versionCode {code}, versionName {name}, location only, no backup, signing from env)")
    else:
        print(f"{len(changed)} written (versionCode {code}, versionName {name})")


if __name__ == "__main__":
    main()
