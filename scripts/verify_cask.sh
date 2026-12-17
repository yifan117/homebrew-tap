#!/bin/bash
set -euo pipefail

version="${1:?Pass the expected Orbit release version}"
appdir="${RUNNER_TEMP:?Run this verifier in an isolated CI runner}/orbit-apps"
if [[ -f release.json ]]; then cp release.json "$RUNNER_TEMP/previous-release.json"; fi
export HOMEBREW_NO_AUTO_UPDATE=1

brew style Casks/orbit.rb
brew tap yifan117/tap "$PWD"
# Tapping clones committed HEAD; the release candidate is still an uncommitted change.
# Install the staged definition, rather than validating the previously published version.
tapdir="$(brew --repo yifan117/tap)"
if [[ "$tapdir" != "$PWD" ]]; then
  cp Casks/orbit.rb "$tapdir/Casks/orbit.rb"
fi
brew trust --cask yifan117/tap/orbit
python3 -c 'import json, subprocess; from scripts.sync_release import cask_values; from pathlib import Path; version, digest = cask_values(Path("Casks/orbit.rb").read_text()); actual = json.loads(subprocess.check_output(["brew", "info", "--json=v2", "--cask", "yifan117/tap/orbit"]))["casks"][0]; assert actual["version"] == version and actual["sha256"] == digest, "Homebrew must use the staged release candidate"'
brew fetch --cask yifan117/tap/orbit
brew install --cask --appdir="$appdir" yifan117/tap/orbit

app="$appdir/Orbit.app"
codesign --verify --deep --strict --verbose=1 "$app"
codesign -dv --verbose=4 "$app" 2> "$RUNNER_TEMP/orbit-signing.txt"
grep -Fx 'TeamIdentifier=3DGB376AF8' "$RUNNER_TEMP/orbit-signing.txt"
test "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$app/Contents/Info.plist")" = 'com.yifan117.Orbit'
test "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$app/Contents/Info.plist")" = "${version%%-*}"
test "$(/usr/libexec/PlistBuddy -c 'Print :LSMinimumSystemVersion' "$app/Contents/Info.plist")" = '14.0'
lipo -archs "$app/Contents/MacOS/Orbit" | grep -w arm64
xcrun stapler validate "$app"
spctl --assess --type execute --verbose=2 "$app"
python3 scripts/release_manifest.py "$app"
python3 scripts/verify_installer.py "$app"
