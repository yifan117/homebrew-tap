#!/bin/bash
set -euo pipefail

version="${1:?Pass the expected Orbit release version}"
appdir="${RUNNER_TEMP:?Run this verifier in an isolated CI runner}/orbit-apps"

brew style Casks/orbit.rb
brew tap yifan117/tap "$PWD"
brew trust --cask yifan117/tap/orbit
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
